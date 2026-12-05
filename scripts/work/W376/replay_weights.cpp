// Independent fold-first rebuild. Attach counts to glyphs only after binning
// each held panel and every fitting panel from their framed positions.
#include <cmath>
#include <cstdio>
#include <vector>

int main() {
    int period, alphabet, first, shift, panels;
    if (std::scanf("%d%d%d%d%d", &period, &alphabet, &first, &shift, &panels) != 5) return 1;
    if (panels != 9 || period <= 0 || period % 2 || alphabet <= 0) return 1;
    using List = std::vector<int>;
    using Rows = std::vector<List>;
    Rows bodies(panels);
    int length = 0;
    for (auto& body : bodies) {
        int n;
        if (std::scanf("%d", &n) != 1 || n < 0) return 1;
        body.resize(n);
        length += n;
        for (auto& token : body) {
            if (std::scanf("%d", &token) != 1 || token < 0 || token >= alphabet) return 1;
        }
    }

    std::vector<double> logarithm(length + alphabet + 1);
    for (int i = 1; i < static_cast<int>(logarithm.size()); ++i) logarithm[i] = std::log(i + 0.0);
    for (unsigned mask = 0; mask < 256; ++mask) {
        const Rows blank(period, List(alphabet));
        std::vector<long double> sums(period * period);
        for (int held = 0; held < panels; ++held) {
            Rows fit = blank;
            Rows validate(period);
            List fit_size(period);
            for (int panel = 0; panel < panels; ++panel) {
                const int start = panel > 0 && (mask & (128U >> (panel - 1))) ? shift : 0;
                int phase = (first + start - 1) % period;
                for (int glyph : bodies[panel]) {
                    if (panel == held) {
                        validate[phase].push_back(glyph);
                    } else {
                        ++fit[phase][glyph];
                        ++fit_size[phase];
                    }
                    if (++phase == period) phase = 0;
                }
            }
            for (int r = 0; r < period; ++r) {
                for (int p = r + 1; p < period; ++p) {
                    const double pooled_norm = logarithm[fit_size[r] + fit_size[p] + alphabet];
                    for (int focal : {r, p}) {
                        const double single_norm = logarithm[fit_size[focal] + alphabet];
                        for (int glyph : validate[focal]) {
                            const long double pool = logarithm[fit[r][glyph] + fit[p][glyph] + 1] - pooled_norm;
                            const long double separate = logarithm[fit[focal][glyph] + 1] - single_norm;
                            sums[r * period + p] += pool - separate;
                        }
                    }
                }
            }
        }
        for (int r = 0; r < period; ++r) {
            for (int p = r + 1; p < period; ++p) {
                std::printf("%lld ", static_cast<long long>(std::nearbyint(sums[r * period + p] * 1'000'000.L)));
            }
        }
        std::putchar('\n');
    }
}
