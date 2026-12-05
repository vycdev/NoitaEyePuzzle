// Search a bounded cover of actual glyph-incidence deletions.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>

constexpr int cycle_size = 83;
constexpr int phase_count = 34;
constexpr int width = 28;
constexpr int node_cap = 200000;
constexpr int query_cpu_seconds = 5;
using Bits = unsigned __int128;
using Columns = std::array<Bits, phase_count>;
using Counts = std::array<std::array<unsigned char, cycle_size>, phase_count>;
using Certificate = std::array<unsigned char, 4>;
using Shapes = std::vector<std::array<int, 3>>;

// Standalone geometry and exact abstract bound, linked from the earlier checks.
Certificate test(const Columns& columns, int width);
Shapes shapes();
int local_bound(const std::array<int, 3>& phases, const Columns& columns,
                const std::array<int, phase_count>& unary, int width, const Shapes& distances);

enum class Status { excluded, survivor, cap };

class Search {
  public:
    Search(const Counts& frequencies, const Shapes& distances, std::clock_t total_stop)
        : counts(frequencies), geometry(distances),
          stop(std::min(std::clock() + query_cpu_seconds * CLOCKS_PER_SEC, total_stop)) {}

    Status run(int budget) {
        Columns start{}, locks{};
        for (int p = 0; p < phase_count; ++p) {
            for (int glyph = 0; glyph < cycle_size; ++glyph) {
                if (counts[p][glyph]) {
                    start[p] |= Bits{1} << glyph;
                }
            }
        }
        return visit(start, locks, budget);
    }

    const std::vector<Certificate>& proof() const {
        return records;
    }

  private:
    Status visit(Columns& columns, Columns locks, int budget) {
        if (records.size() >= node_cap || std::clock() >= stop) {
            return Status::cap;
        }
        Certificate cert = test(columns, width);
        if (cert[0] == 0) {
            records.push_back(cert);
            return Status::survivor;
        }
        if (cert[0] == 1) {
            const auto overflow = std::bitset<64>(static_cast<std::uint64_t>(columns[cert[1]])).count()
                + std::bitset<64>(static_cast<std::uint64_t>(columns[cert[1]] >> 64)).count();
            if (static_cast<int>(overflow) - width > budget) {
                cert[0] = 4;
                records.push_back(cert);
                return Status::excluded;
            }
        } else if (cert[0] == 3) {
            std::sort(cert.begin() + 1, cert.end());
            const std::array<int, 3> culprit{cert[1], cert[2], cert[3]};
            const std::array<int, phase_count> unary{};
            // The one-column gate passed, so this triple has no unary deficit.
            if (local_bound(culprit, columns, unary, width, geometry) > budget) {
                cert[0] = 5;
                records.push_back(cert);
                return Status::excluded;
            }
        } else {
            throw std::runtime_error("unexpected geometry certificate");
        }
        records.push_back(cert);
        const int phase_options = cert[0] == 1 ? 1 : 3;
        for (int i = 1; i <= phase_options; ++i) {
            const auto phase = cert[i];
            for (int glyph = 0; glyph < cycle_size; ++glyph) {
                const Bits bit = Bits{1} << glyph;
                const auto cost = counts[phase][glyph];
                if (cost > budget || !(columns[phase] & bit) || (locks[phase] & bit)) {
                    continue;
                }
                columns[phase] ^= bit;
                const Status found = visit(columns, locks, budget - cost);
                columns[phase] ^= bit;
                if (found != Status::excluded) {
                    return found;
                }
                locks[phase] |= bit;
            }
        }
        return Status::excluded;
    }

    const Counts& counts;
    const Shapes& geometry;
    std::clock_t stop;
    std::vector<Certificate> records;
};

int main(int argc, char** argv) {
    try {
        if (argc != 3) {
            throw std::runtime_error("expected proof_path cpu_cap");
        }
        const auto started = std::clock();
        const auto stop = started + static_cast<std::clock_t>(std::stoi(argv[2])) * CLOCKS_PER_SEC;
        const auto distances = shapes();
        std::ofstream out(argv[1], std::ios::binary);
        if (!out) {
            throw std::runtime_error("cannot open exact-erasure proof stream");
        }
        int queries;
        if (!(std::cin >> queries)) {
            throw std::runtime_error("missing query count");
        }
        for (int i = 0; i < queries; ++i) {
            int budget;
            std::cin >> budget;
            Counts counts{};
            for (auto& row : counts) {
                for (auto& count : row) {
                    int input;
                    if (!(std::cin >> input) || input < 0 || input > 255) {
                        throw std::runtime_error("invalid incidence count");
                    }
                    count = static_cast<unsigned char>(input);
                }
            }
            Search search(counts, distances, stop);
            const auto result = search.run(budget);
            const auto& proof = search.proof();
            if (result == Status::cap) {
                std::cout << "cap 0 " << proof.size() << '\n';
            } else {
                std::cout << (result == Status::excluded ? "exclude" : "survive") << ' '
                          << proof.size() << ' ' << proof.size() << '\n';
                for (const auto& cert : proof) {
                    out.write(reinterpret_cast<const char*>(cert.data()), cert.size());
                }
            }
        }
        std::cout << "cpu " << static_cast<double>(std::clock() - started) / CLOCKS_PER_SEC << '\n';
        if (!out) {
            throw std::runtime_error("could not write exact-erasure proof");
        }
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
