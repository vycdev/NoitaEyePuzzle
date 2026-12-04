#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <vector>

namespace {
using Word = std::uint64_t;
using Wide = __uint128_t;
constexpr int limit = 37;
using Domains = std::array<Wide, limit>;
using Binomial = std::array<std::array<Word, limit + 1>, limit + 1>;

Word flag(int i) { return Word{1} << i; }
int low(Word bits) { return __builtin_ctzll(bits); }
int count(Word bits) { return __builtin_popcountll(bits); }

struct Address {
    int index;
    int kept_edges;
    Domains graph{};
};

std::vector<Address> build(int period, int later, const Word* demand, Word anchor) {
    std::vector<Address> result;
    for (int site = 0; site < period; ++site) {
        if (anchor & flag(site)) {
            continue;
        }
        Address address{site, 0, {}};
        for (int origin = 1; origin < period; ++origin) {
            for (int label = 0; label < later; ++label) {
                if (!(demand[label] & flag((site + period - origin) % period))) {
                    address.graph[origin - 1] |= Wide{1} << label;
                    ++address.kept_edges;
                }
            }
        }
        result.push_back(address);
    }
    std::sort(result.begin(), result.end(), [](const Address& a, const Address& b) {
        return a.kept_edges == b.kept_edges ? a.index < b.index : a.kept_edges < b.kept_edges;
    });
    return result;
}

Binomial binomial(int n) {
    Binomial values{};
    for (int i = 0; i <= n; ++i) {
        values[i][0] = values[i][i] = 1;
        for (int j = 1; j < i; ++j) {
            values[i][j] = values[i - 1][j - 1] + values[i - 1][j];
        }
    }
    return values;
}

struct Interval {
    Word start;
    Word length;
};

Interval interval(Word prefix, int candidates, int remaining, const Binomial& choose) {
    int left = 0;
    Word start = 0;
    for (; prefix; prefix &= prefix - 1) {
        const int position = low(prefix);
        start += choose[candidates - left][remaining] - choose[candidates - position][remaining];
        left = position + 1;
        --remaining;
    }
    return {start, choose[candidates - left][remaining]};
}

int check(std::FILE* source, std::FILE* candidates, int period, int later, int cap,
          const Word* demand, Word anchor, bool exhausted, double seconds, Word* stats) {
    if (count(anchor) > cap) {
        return std::fgetc(source) == EOF && !std::ferror(source) ? 0 : -2;
    }
    const auto deadline = std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC);
    const auto sites = build(period, later, demand, anchor);
    const int n = static_cast<int>(sites.size());
    const int omit = period - cap;
    const auto choose = binomial(n);
    const Word total = choose[n][omit];
    if (stats[0] > total) {
        return -3;
    }
    const Word all_origins = flag(period - 1) - 1;
    const Word all_sites = flag(period) - 1;
    std::array<Domains, limit + 1> levels{};
    levels[0].fill((Wide{1} << later) - 1);
    Word previous = 0;
    for (;;) {
        Word entry[2];
        const auto read = std::fread(entry, 1, sizeof(entry), source);
        if (!read && std::feof(source)) {
            break;
        }
        if (read != sizeof(entry) || std::ferror(source)) {
            return -2;
        }
        if ((stats[1] & 2047) == 0 && std::clock() >= deadline) {
            return -1;
        }
        const auto [prefix, origins] = entry;
        if ((prefix >> n) || count(prefix) > omit || (origins & ~all_origins)) {
            return -2;
        }
        const auto range = interval(prefix, n, omit, choose);
        if (!range.length || range.start != stats[0] || range.length > total - stats[0]) {
            return -3;
        }
        const Word difference = previous ^ prefix;
        const Word shared = difference ? flag(low(difference)) - 1 : prefix;
        int depth = count(prefix & shared);
        for (Word changed = prefix & ~shared; changed; changed &= changed - 1) {
            const auto& permitted = sites[low(changed)].graph;
            for (int row = 0; row < period - 1; ++row) {
                levels[depth + 1][row] = levels[depth][row] & permitted[row];
            }
            ++depth;
        }
        if (origins) {
            Wide neighbors = 0;
            for (Word seen = origins; seen; seen &= seen - 1) {
                neighbors |= levels[depth][low(seen)];
            }
            if (count(static_cast<Word>(neighbors)) + count(static_cast<Word>(neighbors >> 64))
                >= count(origins)) {
                return -4;
            }
        } else {
            if (count(prefix) != omit) {
                return -3;
            }
            Word support = all_sites;
            for (Word rest = prefix; rest; rest &= rest - 1) {
                support ^= flag(sites[low(rest)].index);
            }
            if (std::fwrite(&support, sizeof(support), 1, candidates) != 1) {
                return -2;
            }
            ++stats[2];
        }
        previous = prefix;
        stats[0] += range.length;
        ++stats[1];
    }
    return exhausted && stats[0] != total ? -3 : 0;
}
}  // namespace

extern "C" int audit_catalog(int period, int later, int cap, const std::uint64_t* demand,
                             std::uint64_t anchor, std::uint64_t start_rank, int exhausted,
                             double seconds, std::uint64_t* stats,
                             const char* path, const char* supports) {
    std::fill_n(stats, 3, 0);
    stats[0] = start_rank;
    if (period < 2 || period > limit || later < period - 1 || later > 81
        || cap < 0 || cap > period || seconds <= 0) {
        return -2;
    }
    auto* proof = std::fopen(path, "rb");
    if (!proof) {
        return -2;
    }
    auto* output = std::fopen(supports, "wb");
    if (!output) {
        std::fclose(proof);
        return -2;
    }
    const int status = check(proof, output, period, later, cap, demand, anchor, exhausted,
                             seconds, stats);
    const int proof_status = std::fclose(proof);
    const int output_status = std::fclose(output);
    return proof_status || output_status ? -2 : status;
}
