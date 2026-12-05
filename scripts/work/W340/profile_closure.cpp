// Narrow exact difference domains without choosing a chart or any ranks.
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

namespace {
using Mask = __uint128_t;
using Clock = std::chrono::steady_clock;

int popcount(Mask mask) {
    return __builtin_popcountll(static_cast<std::uint64_t>(mask))
           + __builtin_popcountll(static_cast<std::uint64_t>(mask >> 64));
}

int least_bit(Mask mask) {
    const auto low = static_cast<std::uint64_t>(mask);
    return low ? __builtin_ctzll(low) : 64 + __builtin_ctzll(static_cast<std::uint64_t>(mask >> 64));
}

Mask singleton(int rank) { return Mask{1} << rank; }

int modulo(int value, int field) {
    const int remainder = value % field;
    return remainder < 0 ? remainder + field : remainder;
}

Mask negate(Mask mask, int field) {
    Mask answer = 0;
    while (mask) {
        const int d = least_bit(mask);
        answer |= singleton((field - d) % field);
        mask &= mask - 1;
    }
    return answer;
}

Mask under_sum(Mask a, Mask b, Mask target, int field, Mask full) {
    const int al = popcount(a);
    const int bl = popcount(b);
    if (al + bl > field) {
        return target;
    }
    if (al > bl) {
        std::swap(a, b);
    }
    Mask union_ = 0;
    while (a) {
        const int d = least_bit(a);
        union_ |= ((b << d) & full) | (b >> (field - d));
        if ((union_ & target) == target) {
            return target;
        }
        a &= a - 1;
    }
    return union_ & target;
}

struct Revision {
    int from, via, to;
};

class Domains {
  public:
    explicit Domains(int field_size)
        : size(field_size), full(singleton(size) - 1), values(size * size, full ^ 1) {
        for (int i = 0; i < size; ++i) {
            at(i, i) = 1;
        }
    }

    void observe(int a, int b, int drift, Mask profile) {
        Mask allowed = 0;
        for (int d = 0; d < size; ++d) {
            if (profile & singleton(modulo(d - drift, size))) {
                allowed |= singleton(d);
            }
        }
        at(a, b) &= allowed;
        at(b, a) = negate(at(a, b), size);
    }

    void close(const Clock::time_point& deadline) {
        for (Mask allowed : values) {
            if (allowed == 0) {
                print("initial");
                return;
            }
        }
        while (true) {
            const auto prior_count = revisions.size();
            for (int k = 0; k < size; ++k) {
                if (Clock::now() >= deadline) {
                    print("cap");
                    return;
                }
                for (int a = 0; a < size; ++a) {
                    if (a == k) {
                        continue;
                    }
                    for (int b = a + 1; b < size; ++b) {
                        if (b == k) {
                            continue;
                        }
                        Mask& target = at(a, b);
                        const Mask narrowed = under_sum(at(a, k), at(k, b), target, size, full);
                        if (narrowed != target) {
                            revisions.push_back({a, k, b});
                            target = narrowed;
                            at(b, a) = negate(target, size);
                            if (target == 0) {
                                print("empty");
                                return;
                            }
                        }
                    }
                }
            }
            if (revisions.size() == prior_count) {
                print("fixed");
                return;
            }
        }
    }

  private:
    Mask& at(int a, int b) { return values[a * size + b]; }

    void print(const std::string& reason) const {
        std::cout << reason << ' ' << revisions.size() << '\n';
        for (const auto& step : revisions) {
            std::cout << step.from << ' ' << step.via << ' ' << step.to << '\n';
        }
    }

    int size;
    Mask full;
    std::vector<Mask> values;
    std::vector<Revision> revisions;
};
}  // namespace

int main(int argc, char** argv) {
    assert(argc == 2);
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    const auto budget = std::chrono::duration_cast<Clock::duration>(std::chrono::duration<double>(std::stod(argv[1])));
    const auto deadline = Clock::now() + budget;
    int field, count, profile_size;
    while (std::cin >> field >> count >> profile_size && Clock::now() < deadline) {
        assert(field >= 3 && field <= 83 && count >= 0);
        Mask profile = 0;
        while (profile_size--) {
            int rank;
            std::cin >> rank;
            profile |= singleton(rank);
        }
        Domains domains(field);
        for (int i = 0; i < count; ++i) {
            int prior, current, tick;
            std::cin >> prior >> current >> tick;
            domains.observe(prior, current, tick, profile);
        }
        domains.close(deadline);
    }
}
