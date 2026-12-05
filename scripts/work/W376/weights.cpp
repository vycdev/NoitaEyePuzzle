// W350 add-one pair gain across leave-one-panel-out folds on training halves.
#include <cmath>
#include <iostream>
#include <vector>

int main() {
    int period, labels, frame, offset, panels;
    if (!(std::cin >> period >> labels >> frame >> offset >> panels)) return 1;
    if (panels != 9 || period <= 0 || period % 2 || labels <= 0) return 1;
    std::vector<std::vector<int>> glyphs(panels);
    int cells = 0;
    for (auto& row : glyphs) {
        int length;
        if (!(std::cin >> length) || length < 0) return 1;
        row.resize(length);
        cells += length;
        for (auto& glyph : row) {
            if (!(std::cin >> glyph) || glyph < 0 || glyph >= labels) return 1;
        }
    }

    std::vector<long double> logs(cells + labels + 1);
    for (int i = 1; i < static_cast<int>(logs.size()); ++i) logs[i] = std::log(i + 0.0L);
    const int masks = 1 << (panels - 1);
    using Bin = std::vector<int>;
    using Histogram = std::vector<Bin>;
    const Histogram empty_counts(period, Bin(labels));
    const Histogram empty_rows(period);
    for (int mask = 0; mask < masks; ++mask) {
        Histogram totals = empty_counts;
        Bin sizes(period);
        std::vector<Histogram> per_panel(panels, empty_counts);
        std::vector<Histogram> entries(panels, empty_rows);
        for (int panel = 0; panel < panels; ++panel) {
            const int start = panel == 0 ? 0 : offset * ((mask >> (panels - 1 - panel)) & 1);
            for (int j = 0; j < static_cast<int>(glyphs[panel].size()); ++j) {
                const int phase = (frame - 1 + j + start) % period;
                const int glyph = glyphs[panel][j];
                ++per_panel[panel][phase][glyph];
                ++totals[phase][glyph];
                ++sizes[phase];
                entries[panel][phase].push_back(glyph);
            }
        }
        for (int a = 0; a < period; ++a) {
            for (int b = a + 1; b < period; ++b) {
                long double gain = 0;
                for (int panel = 0; panel < panels; ++panel) {
                    const auto& left = entries[panel][a];
                    const auto& right = entries[panel][b];
                    const int seen_a = sizes[a] - static_cast<int>(left.size());
                    const int seen_b = sizes[b] - static_cast<int>(right.size());
                    const auto pooled_denominator = logs[seen_a + seen_b + labels];
                    gain += left.size() * (logs[seen_a + labels] - pooled_denominator);
                    gain += right.size() * (logs[seen_b + labels] - pooled_denominator);
                    for (int glyph : left) {
                        const int count_a = totals[a][glyph] - per_panel[panel][a][glyph];
                        const int count_b = totals[b][glyph] - per_panel[panel][b][glyph];
                        gain += logs[count_a + count_b + 1] - logs[count_a + 1];
                    }
                    for (int glyph : right) {
                        const int count_a = totals[a][glyph] - per_panel[panel][a][glyph];
                        const int count_b = totals[b][glyph] - per_panel[panel][b][glyph];
                        gain += logs[count_a + count_b + 1] - logs[count_b + 1];
                    }
                }
                std::cout << static_cast<long long>(std::nearbyint(1'000'000.L * gain)) << ' ';
            }
        }
        std::cout << '\n';
    }
}
