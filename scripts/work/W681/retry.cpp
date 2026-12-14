// W681: stream each spelling-derived seed through fixed distinct-draw setups.
// Input uint32 seeds, output indexed by (seed, rule, rows, [state,draws]).
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>

int main() {
    using U = uint32_t;
    using L = uint64_t;
    constexpr U p = 2147483647;
    const auto t0 = std::chrono::steady_clock::now();
    const int milestones[] = {1,27,30,74,82,83};
    U seed;
    long long total = 0;
    int max_draws = 0;
    while (std::fread(&seed, sizeof(seed), 1, stdin)) {
        if (!seed || seed >= p) return 1;
        for (int n : {27,30,74,82,83}) {
            for (int rounded : {0,1}) for (int force : {0,1}) {
                U x = seed;
                std::array<unsigned char,83> seen{};
                int draws = 0, m = 0;
                for (int row = 1; row <= (n < 82 ? 1 : 83); ++row) {
                    int distinct = 0, start = draws;
                    do {
                        if (++draws - start > 100000) return 2;
                        x = (L(x)*16807)%p;
                        const int j = (L(n-rounded)*x + rounded*(p/2)) / p;
                        distinct += seen[j] != row;
                        seen[j] = row;
                    } while (distinct < n-force);
                    max_draws = std::max(max_draws,draws-start);
                    if (row == milestones[m]) {
                        U out[] = {x, U(draws)};
                        if (std::fwrite(out, sizeof(U), 2, stdout)!=2) return 3;
                        ++m;
                    }
                }
                total += draws;
            }
        }
    }
    const double t = std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();
    std::fprintf(stderr,"%lld %d %.6f\n",total,max_draws,t);
    return std::ferror(stdin) ? 4 : 0;
}
