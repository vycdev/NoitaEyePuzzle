// Verify a rounded dual against every legal column with exact integer arithmetic.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <limits>
#include <set>

using Row = std::array<uint8_t, 6>;

uint64_t code(const Row& row) {
    uint64_t value = 0;
    for (uint8_t item : row) value = (value << 8) | item;
    return value;
}

int main(int argc, char** argv) {
    if (argc != 3) {
        std::cerr << "usage: verify_price certificate_text native_catalog\n";
        return 2;
    }
    const auto start = std::clock();
    std::ifstream cert(argv[1]);
    int slots, strict_count;
    int64_t scale, price, expected;
    cert >> slots >> scale >> price >> expected >> strict_count;
    assert(cert && slots == 27 && scale > 0 && strict_count > 0);
    std::array<int64_t, 83> weights{};
    int64_t total = slots * price;
    for (auto& weight : weights) {
        cert >> weight;
        total += weight;
    }
    assert(cert && total == expected);
    std::set<uint64_t> strict;
    for (int i = 0; i < strict_count; ++i) {
        int n, label;
        cert >> n;
        assert(1 <= n && n <= 5);
        Row row{};
        row.fill(255);
        row[0] = n;
        for (int j = 1; j <= n; ++j) {
            cert >> label;
            assert(label >= 0 && label < 83 && (j == 1 || label > row[j - 1]));
            row[j] = label;
        }
        assert(cert && strict.insert(code(row)).second);
    }
    std::ifstream menu(argv[2], std::ios::binary);
    assert(menu);
    size_t visited = 0, strict_seen = 0;
    int64_t smallest_slack = std::numeric_limits<int64_t>::max();
    for (Row row; menu.read(reinterpret_cast<char*>(row.data()), row.size());) {
        int n = row[0];
        assert(1 <= n && n <= 5);
        const bool cheap = strict.count(code(row));
        int64_t lhs = price;
        for (int j = 1; j <= n; ++j) {
            assert(row[j] < 83 && (j == 1 || row[j] > row[j - 1]));
            lhs += weights[row[j]];
        }
        for (int j = n + 1; j <= 5; ++j) assert(row[j] == 255);
        const int64_t slack = (cheap ? 0 : scale) - lhs;
        assert(slack >= 0);
        smallest_slack = std::min(smallest_slack, slack);
        strict_seen += cheap;
        ++visited;
    }
    assert(menu.eof() && menu.gcount() == 0 && strict_seen == strict.size() && smallest_slack == 0);
    const int64_t bound = total / scale + (total % scale > 0);
    std::cout << visited << ' ' << strict_seen << ' ' << total << ' ' << bound << ' '
              << double(std::clock() - start) / CLOCKS_PER_SEC << '\n';
}
