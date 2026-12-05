// Replay the citation stream with literal rotated banks and oriented offsets.
#include <array>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>

constexpr int cycle_size = 83;
constexpr int phase_count = 34;
constexpr int panel_count = 9;
using Set = unsigned __int128;
using Local = std::array<std::array<Set, phase_count>, panel_count>;
using Origins = std::array<int, panel_count>;
using Certificate = std::array<unsigned char, 4>;
using Tallies = std::array<std::array<std::uint64_t, 4>, 4>;

constexpr Set ring = (Set{1} << cycle_size) - 1;

int cardinality(Set s) {
    return __builtin_popcountll(static_cast<std::uint64_t>(s))
         + __builtin_popcountll(static_cast<std::uint64_t>(s >> 64));
}

Local read_local() {
    Local rows{};
    for (auto& row : rows) {
        for (auto& column : row) {
            std::uint64_t low, high;
            if (!(std::cin >> low >> high) || high >= (std::uint64_t{1} << (cycle_size - 64))) {
                throw std::runtime_error("invalid local-phase glyph set");
            }
            column = (static_cast<Set>(high) << 64) | low;
        }
    }
    return rows;
}

std::array<int, panel_count> column_offsets(const Origins& origins, int phase) {
    std::array<int, panel_count> indices{};
    for (int p = 0; p < panel_count; ++p) {
        indices[p] = (phase + phase_count - origins[p]) % phase_count;
    }
    return indices;
}

Set collect(const Local& local, const Origins& origins, int phase) {
    if (phase < 0 || phase >= phase_count) {
        throw std::runtime_error("invalid cited phase");
    }
    const auto indices = column_offsets(origins, phase);
    Set result = 0;
    for (int i = 0; i < panel_count; ++i) {
        result |= local[i][indices[i]];
    }
    return result;
}

class Banks {
  public:
    explicit Banks(int width) {
        std::array<Set, cycle_size> literal{};
        for (int start = 0; start < cycle_size; ++start) {
            for (int j = 0; j < width; ++j) {
                literal[start] |= Set{1} << ((start + j) % cycle_size);
            }
        }
        for (int shift = 0; shift < cycle_size; ++shift) {
            const auto joined = cardinality(literal[0] | literal[shift]);
            const auto shared = cardinality(literal[0] & literal[shift]);
            for (int overlap_need = 0; overlap_need <= shared; ++overlap_need) {
                for (int union_need = 0; union_need <= joined; ++union_need) {
                    table[overlap_need][union_need] |= Set{1} << shift;
                }
            }
        }
    }

    Set offsets(Set a, Set b) const {
        return table[cardinality(a & b)][cardinality(a | b)];
    }

    static bool triple(Set ab, Set ac, Set bc) {
        while (ab != 0) {
            const auto low = static_cast<std::uint64_t>(ab);
            const int a = low != 0 ? __builtin_ctzll(low) : 64 + __builtin_ctzll(static_cast<std::uint64_t>(ab >> 64));
            const Set shifted = a == 0 ? bc : ((bc << a) & ring) | (bc >> (cycle_size - a));
            if ((ac & shifted) != 0) {
                return true;
            }
            ab &= ab - 1;
        }
        return false;
    }

  private:
    std::array<std::array<Set, cycle_size + 1>, cycle_size + 1> table{};
};

bool checked_failure(const Local& local, const Origins& origins, const Banks& banks,
                     const Certificate& cert, int width) {
    if (cert[0] == 1) {
        return cardinality(collect(local, origins, cert[1])) > width;
    }
    if (cert[1] == cert[2] || (cert[0] == 3 && (cert[1] == cert[3] || cert[2] == cert[3]))) {
        throw std::runtime_error("repeated phase in certificate");
    }
    const auto a = collect(local, origins, cert[1]);
    const auto b = collect(local, origins, cert[2]);
    const auto ab = banks.offsets(a, b);
    if (cert[0] == 2) {
        return ab == 0;
    }
    if (cert[0] != 3) {
        throw std::runtime_error("unknown certificate type");
    }
    const auto c = collect(local, origins, cert[3]);
    return !Banks::triple(ab, banks.offsets(a, c), banks.offsets(b, c));
}

int independent_test(const Local& local, const Origins& origins, const Banks& banks, int width) {
    std::array<Set, phase_count> columns{};
    for (int phase = 0; phase < phase_count; ++phase) {
        columns[phase] = collect(local, origins, phase);
        if (cardinality(columns[phase]) > width) {
            return 1;
        }
    }
    std::array<std::array<Set, phase_count>, phase_count> pair{};
    for (int a = 0; a < phase_count; ++a) {
        for (int b = a + 1; b < phase_count; ++b) {
            pair[a][b] = banks.offsets(columns[a], columns[b]);
            if (pair[a][b] == 0) {
                return 2;
            }
        }
    }
    for (int a = 0; a < phase_count; ++a) {
        for (int b = a + 1; b < phase_count; ++b) {
            for (int c = b + 1; c < phase_count; ++c) {
                if (!Banks::triple(pair[a][b], pair[a][c], pair[b][c])) {
                    return 3;
                }
            }
        }
    }
    return 0;
}

class Replay {
  public:
    Replay(const Local& rows, std::istream& source, int maximum)
        : local(rows), stream(source), cap(maximum), started(std::clock()), banks(28) {}

    void decode_all(std::array<int, 3> labels, int count) {
        int base_limit = 1;
        for (int i = 1; i < panel_count; ++i) {
            base_limit *= count;
        }
        for (int index = 0; index < base_limit && !incomplete; ++index) {
            Origins sequence{};
            std::array<bool, 3> seen{};
            seen[0] = true;
            int digits = index;
            for (int p = panel_count - 1; p >= 1; --p) {
                const int next = digits % count;
                digits /= count;
                seen[next] = true;
                sequence[p] = labels[next];
            }
            if ((count >= 2 && !seen[1]) || (count == 3 && !seen[2])) {
                continue;
            }
            if ((validated % 4096) == 0 && std::clock() - started >= static_cast<std::clock_t>(cap) * CLOCKS_PER_SEC) {
                incomplete = true;
                break;
            }
            Certificate record{};
            if (!stream.read(reinterpret_cast<char*>(record.data()), record.size())) {
                if (stream.gcount() != 0) {
                    throw std::runtime_error("truncated fixed-size certificate");
                }
                incomplete = true;
                break;
            }
            const auto code = record[0];
            const bool valid = code == 0 ? independent_test(local, sequence, banks, 28) == 0
                                         : checked_failure(local, sequence, banks, record, 28);
            if (!valid) {
                throw std::runtime_error("failed certificate at vector " + std::to_string(validated));
            }
            ++tallies[count][code];
            ++validated;
        }
    }

    void report() const {
        if (!incomplete && stream.peek() != std::char_traits<char>::eof()) {
            throw std::runtime_error("certificate stream has trailing bytes");
        }
        for (int i = 1; i <= 3; ++i) {
            std::cout << i;
            for (auto count : tallies[i]) {
                std::cout << ' ' << count;
            }
            std::cout << '\n';
        }
        std::cout << "cap " << incomplete << " cpu "
                  << static_cast<double>(std::clock() - started) / CLOCKS_PER_SEC << '\n';
    }

  private:
    const Local& local;
    std::istream& stream;
    int cap;
    std::clock_t started;
    Banks banks;
    Tallies tallies{};
    std::uint64_t validated = 0;
    bool incomplete = false;
};

int main(int argc, char** argv) {
    try {
        const std::string mode = argc > 1 ? argv[1] : "";
        if (mode == "single" && argc == 2) {
            int trials;
            if (!(std::cin >> trials)) {
                throw std::runtime_error("missing preflight trial count");
            }
            for (int i = 0; i < trials; ++i) {
                const auto local = read_local();
                int width;
                Origins origins{};
                std::cin >> width;
                for (auto& origin : origins) {
                    if (!(std::cin >> origin) || origin < 0 || origin >= phase_count) {
                        throw std::runtime_error("invalid control origin");
                    }
                }
                std::cout << independent_test(local, origins, Banks(width), width) << '\n';
            }
        } else if (mode == "replay" && argc == 4) {
            const auto local = read_local();
            std::ifstream proofs(argv[2], std::ios::binary);
            if (!proofs) {
                throw std::runtime_error("could not open certificate stream");
            }
            Replay replay(local, proofs, std::stoi(argv[3]));
            replay.decode_all({0, 0, 0}, 1);
            for (int a = 1; a < phase_count; ++a) {
                replay.decode_all({0, a, 0}, 2);
            }
            for (int a = 1; a < phase_count; ++a) {
                for (int b = a + 1; b < phase_count; ++b) {
                    replay.decode_all({0, a, b}, 3);
                }
            }
            replay.report();
        } else {
            throw std::runtime_error("expected single or replay certificate_path cpu_cap");
        }
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
