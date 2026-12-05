#include <array>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <map>
#include <utility>
#include <vector>

namespace {
using Word = std::uint64_t;
struct Group {
    Word absent_lo;
    Word absent_hi;
    Word banks;
};

std::vector<Group> read_groups(const char* path) {
    std::map<std::pair<Word, Word>, Word> counts;
    auto* file = std::fopen(path, "rb");
    if (!file) {
        return {};
    }
    std::array<Word, 3> row{};
    std::size_t got = 0;
    while ((got = std::fread(row.data(), 1, sizeof(row), file)) == sizeof(row)) {
        ++counts[{~row[1], ((Word{1} << 18) - 1) ^ row[2]}];
    }
    const bool ok = got == 0 && std::feof(file);
    std::fclose(file);
    std::vector<Group> out;
    if (ok) {
        for (const auto& entry : counts) {
            out.push_back({entry.first.first, entry.first.second, entry.second});
        }
    }
    return out;
}
}  // namespace

extern "C" int scan_complements(const char* first, const char* second, double seconds,
                               std::uint64_t* groups, std::uint64_t* banks,
                               std::uint64_t* totals) {
    const auto deadline = std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC);
    const auto left = read_groups(first);
    const auto right = read_groups(second);
    totals[0] = left.size();
    totals[1] = right.size();
    if (left.empty() || right.empty()) {
        return -2;
    }
    for (const auto& a : left) {
        if (std::clock() >= deadline) {
            return -1;
        }
        for (const auto& b : right) {
            const int missing = __builtin_popcountll(a.absent_lo & b.absent_lo)
                              + __builtin_popcountll(a.absent_hi & b.absent_hi);
            const int eligible = 82 - missing;
            ++groups[eligible];
            banks[eligible] += a.banks * b.banks;
        }
        ++totals[2];
    }
    return 0;
}
