// Width-neighbor audit and archived start replay. No solver-side answer inputs.
#include "jm2096_sm_core.hpp"
#include "jm2096_width.hpp"

int main() {
    using namespace sm2092;
    try {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        Timer timer;
        Input in{};
        char arm;
        int bodies;
        if (!(std::cin >> arm >> timer.budget >> timer.deadline >> in.n >> in.readers >> in.word
                      >> bodies >> in.space >> in.extra) ||
            in.n < MinSize || in.n > Cards || bodies < 1 || bodies > Bodies ||
            in.space < 0 || in.space >= in.n || in.extra < 0 || in.extra >= in.n ||
            in.readers < 2 || in.readers > in.n / 2)
            throw std::runtime_error("width packet");
        auto deck = identity(), first_pull = identity(), second_pull = identity();
        for (int i = 0; i < in.n; ++i) std::cin >> deck[i];
        for (int i = 0; i < in.n; ++i) std::cin >> first_pull[i];
        for (int i = 0; i < in.n; ++i) std::cin >> second_pull[i];
        if (!permutation(deck, in.n) || !permutation(first_pull, in.n) ||
            !permutation(second_pull, in.n))
            throw std::runtime_error("width audit permutation");
        in.space_push = inverse(first_pull, in.n);
        in.bounds.push_back(0);
        for (int b = 0; b < bodies; ++b) {
            int len;
            if (!(std::cin >> len) || len < 1 || len > 1027) throw std::runtime_error("body length");
            for (int i = 0; i < len; ++i) {
                int glyph;
                if (!(std::cin >> glyph) || glyph < 0 || glyph >= in.n)
                    throw std::runtime_error("glyph out of range");
                in.glyphs.push_back(glyph);
            }
            in.bounds.push_back(int(in.glyphs.size()));
        }
        const auto push = inverse(second_pull, in.n);
        if (arm == 'A') {
            jm2096::width_neighbors(in, push, width(push, in.n), [&](const Row& trial) {
                const int score = in.value(deck, trial);
                std::cout << "neighbor " << (score == NoScore ? -1 : score);
                print_row(inverse(trial, in.n), in.n);
            }, [&] { return timer.expired(); });
        } else if (arm == 'D') {
            const int initial = in.value(deck, push);
            uint64_t tests = 0;
            int changes = 0;
            const auto best = jm2096::descend(in, deck, {push, initial, 0}, 64, [&] {
                return timer.expired();
            }, tests, changes);
            std::cout << "final " << initial << ' ' << best.score << ' ' << tests << ' ' << changes;
            print_row(inverse(best.push, in.n), in.n);
        } else {
            throw std::runtime_error("unknown width audit arm");
        }
        std::cout << "cpu " << timer.cpu() << '\n';
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
