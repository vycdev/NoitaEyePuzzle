// Independent literal Cartesian enumeration for the 5–7-card controls.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>

namespace {
template<int n> using Deck = std::array<uint8_t,n>;

template<int n> class Oracle {
    int a, m;
    std::vector<std::vector<Deck<n>>> banks;
    std::vector<std::vector<int>> cipher;
    std::array<int,n> reader{};
    std::array<uint32_t,n> choice{};
    std::array<const Deck<n>*,n> rows{};
    Deck<n> reset{};
    std::ofstream out;

    bool check() {
        for (const auto& line : cipher) {
            Deck<n> current = reset;
            for (int glyph : line) {
                int slot = 0;
                while (current[slot] != glyph) ++slot;
                int x = reader[slot];
                if (x < 0) return false;
                Deck<n> next;
                const Deck<n>& row = *rows[x];
                for (int i = 0; i < n; ++i) next[i] = current[row[i]];
                current = next;
            }
        }
        return true;
    }

    void product(int x) {
        if (x == a) {
            ++tuples;
            if (check()) {
                ++compatible;
                out.write(reinterpret_cast<const char*>(reset.data()), n);
                out.write(reinterpret_cast<const char*>(choice.data()), a * sizeof(uint32_t));
            }
            return;
        }
        for (uint32_t index = 0; index < banks[x].size(); ++index) {
            choice[x] = index;
            rows[x] = &banks[x][index];
            product(x + 1);
        }
    }

public:
    uint64_t tuples = 0, compatible = 0;
    Oracle(const char* input, const char* catalogues, const char* output)
        : out(output, std::ios::binary) {
        std::ifstream in(input), bank_file(catalogues);
        int cards = 0;
        in >> cards >> a >> m;
        if (cards != n) throw std::runtime_error("wrong control size");
        reader.fill(-1);
        for (int x = 0, slot; x < a; ++x) {
            in >> slot;
            reader[slot] = x;
            int count, source;
            bank_file >> count;
            auto& bank = banks.emplace_back();
            for (int j = 0; j < count; ++j) {
                Deck<n> row{};
                for (int i = 0; i < n; ++i) {
                    bank_file >> source;
                    row[i] = uint8_t((source + 1) % n);
                }
                bank.push_back(row);
            }
        }
        if (!bank_file) throw std::runtime_error("bad bank file");
        for (int line = 0, length; line < m; ++line) {
            in >> length;
            auto& body = cipher.emplace_back(length);
            for (int& glyph : body) in >> glyph;
        }
        if (!in) throw std::runtime_error("bad input");

        uint64_t product_size = 1;
        for (const auto& bank : banks) product_size *= bank.size();
        std::iota(reset.begin(), reset.end(), 0);
        do {
            if constexpr (n == 7) {
                // Every tuple at this reset has the same first read, even when all
                // moves vary. Account for a rejected block without cycling its rows.
                bool root_ok = true;
                for (const auto& line : cipher) {
                    int slot = int(std::find(reset.begin(), reset.end(), line[0]) - reset.begin());
                    root_ok &= reader[slot] >= 0;
                }
                if (!root_ok) {
                    tuples += product_size;
                    continue;
                }
            }
            product(0);
        } while (std::next_permutation(reset.begin(), reset.end()));
    }
};

template<int n> void test(char** argv) {
    Oracle<n> oracle(argv[1], argv[2], argv[3]);
    std::cout << oracle.tuples << ' ' << oracle.compatible << '\n';
}
}

int main(int argc, char** argv) {
    if (argc != 4) return 1;
    int n = 0;
    std::ifstream(argv[1]) >> n;
    switch (n) {
    case 5: test<5>(argv); break;
    case 6: test<6>(argv); break;
    case 7: test<7>(argv); break;
    default: return 1;
    }
}
