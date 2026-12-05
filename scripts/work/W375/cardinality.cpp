#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <vector>

namespace {
using Word = std::uint64_t;
using Wide = __uint128_t;
constexpr int labels = 82;
constexpr int origins = 72;
using Rows = std::array<Wide, origins>;

struct Bank {
    Word support;
    Word low;
    Word high;
};
struct Group {
    Word absent_lo;
    Word absent_hi;
    std::size_t start;
    std::size_t end;
};

bool load(const char* path, std::vector<Bank>& banks, std::vector<Group>& groups) {
    auto* file = std::fopen(path, "rb");
    if (!file) {
        return false;
    }
    Bank bank{};
    std::size_t n = 0;
    while ((n = std::fread(&bank, 1, sizeof(bank), file)) == sizeof(bank)) {
        banks.push_back(bank);
    }
    const bool ok = n == 0 && std::feof(file);
    std::fclose(file);
    if (!ok) {
        return false;
    }
    std::sort(banks.begin(), banks.end(), [](const Bank& a, const Bank& b) {
        if (a.low != b.low) {
            return a.low < b.low;
        }
        if (a.high != b.high) {
            return a.high < b.high;
        }
        return a.support < b.support;
    });
    for (std::size_t i = 0; i < banks.size();) {
        std::size_t j = i + 1;
        while (j < banks.size() && banks[i].low == banks[j].low && banks[i].high == banks[j].high) {
            ++j;
        }
        groups.push_back({~banks[i].low, ((Word{1} << 18) - 1) & ~banks[i].high, i, j});
        i = j;
    }
    return true;
}

class LiteralDomains {
public:
    LiteralDomains(int p, const Word* ticks) : period(p) {
        for (int origin = 0; origin < p; ++origin) {
            for (int label = 0; label < labels; ++label) {
                for (Word set = ticks[label]; set; set &= set - 1) {
                    const int residue = (__builtin_ctzll(set) + origin) % p;
                    required[origin][label] |= Word{1} << residue;
                }
            }
        }
    }

    bool make(const Bank& bank, Wide* rows) const {
        Wide eligible = 0;
        for (int origin = 0; origin < period; ++origin) {
            Wide row = 0;
            for (int label = labels - 1; label >= 0; --label) {
                row = (row << 1) | ((required[origin][label] & ~bank.support) == 0);
            }
            rows[origin] = row;
            eligible |= row;
        }
        return static_cast<Word>(eligible) == bank.low && (eligible >> 64) == bank.high;
    }

private:
    int period;
    std::array<std::array<Word, labels>, 37> required{};
};

int pop(Wide w) {
    return __builtin_popcountll(static_cast<Word>(w))
           + __builtin_popcountll(static_cast<Word>(w >> 64));
}

int take(Wide w) {
    const Word low = static_cast<Word>(w);
    return low ? __builtin_ctzll(low) : 64 + __builtin_ctzll(static_cast<Word>(w >> 64));
}

class Rank {
public:
    int maximum(const Rows& input) {
        owner.fill(-1);
        rows = &input;
        std::array<int, origins> order;
        for (int i = 0; i < origins; ++i) {
            order[i] = i;
        }
        std::sort(order.begin(), order.end(), [&input](int a, int b) {
            const int left = pop(input[a]);
            const int right = pop(input[b]);
            return left != right ? left < right : a > b;
        });
        int matched = 0;
        for (int row : order) {
            seen = 0;
            matched += augment(row);
        }
        return matched;
    }

private:
    bool augment(int row) {
        while (const Wide free = (*rows)[row] & ~seen) {
            const int label = take(free);
            seen |= Wide{1} << label;
            if (owner[label] < 0 || augment(owner[label])) {
                owner[label] = row;
                return true;
            }
        }
        return false;
    }

    std::array<int, labels> owner{};
    const Rows* rows = nullptr;
    Wide seen = 0;
};
}  // namespace

extern "C" int measure_cardinalities(const char* first, const char* second,
                                    const std::uint64_t* ticks_p, const std::uint64_t* ticks_q,
                                    double seconds, std::uint64_t* hist, std::uint64_t* counts) {
    constexpr int p = 35, q = 37;
    const auto deadline = std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC);
    std::vector<Bank> first_banks, second_banks;
    std::vector<Group> left, right;
    if (!load(first, first_banks, left) || !load(second, second_banks, right)) {
        return -2;
    }
    counts[0] = left.size();
    counts[1] = right.size();
    const LiteralDomains a_domain(p, ticks_p), b_domain(q, ticks_q);
    Rank rank;
    Rows rows{};
    int record = -1;
    for (const Group& a : left) {
        if (std::clock() >= deadline) {
            return -1;
        }
        for (const Group& b : right) {
            const int missing = __builtin_popcountll(a.absent_lo & b.absent_lo)
                              + __builtin_popcountll(a.absent_hi & b.absent_hi);
            if (missing > labels - origins) {
                continue;
            }
            ++counts[3];
            for (std::size_t i = a.start; i < a.end; ++i) {
                const Bank& first_bank = first_banks[i];
                if (!a_domain.make(first_bank, rows.data())) {
                    return -3;
                }
                for (std::size_t j = b.start; j < b.end; ++j) {
                    const Bank& second_bank = second_banks[j];
                    if (!b_domain.make(second_bank, rows.data() + p)) {
                        return -3;
                    }
                    const int size = rank.maximum(rows);
                    ++hist[size];
                    ++counts[4];
                    if (size > record) {
                        record = size;
                        counts[5] = first_bank.support;
                        counts[6] = second_bank.support;
                    }
                }
            }
        }
        ++counts[2];
    }
    return 0;
}
