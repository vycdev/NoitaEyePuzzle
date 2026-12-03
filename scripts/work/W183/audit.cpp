// Independent sorted-layer audit. Insert new cards in the post-action deck,
// where the emitted card is always at position 1 after the literal update.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>

uint64_t state_hash(uint64_t state) {
    uint64_t z = state + 0x9e3779b97f4a7c15ULL;
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

struct Observation {
    int mask, emitted;
    std::vector<int> choices;
};

struct OutOfTime {};

struct OutputLayer {
    const std::clock_t limit;
    const int base, retained, emitted;
    unsigned checks = 0;
    std::array<int, 3> post{};
    std::vector<bool> reachable;

    void check_clock() {
        if ((++checks & 1023U) == 0 && std::clock() >= limit) throw OutOfTime{};
    }

    void expand(int entering) {
        check_clock();
        if (!entering) {
            int code = 0;
            for (int j = 2; j >= 0; --j) {
                code *= base;
                if (retained & (1 << j)) code += post[j];
            }
            reachable[code] = true;
            return;
        }
        int j = entering & 1 ? 0 : (entering & 2 ? 1 : 2);
        for (int slot = 1; slot < base; ++slot) {
            if ((slot == 2) != (j == emitted)) continue;
            if (std::find(post.begin(), post.end(), slot) != post.end()) continue;
            post[j] = slot;
            expand(entering - (1 << j));
            post[j] = 0;
        }
    }
};

using LayerSummary = std::pair<int, uint64_t>;

void report(char status, size_t index, const std::vector<LayerSummary>& summaries) {
    std::cout << status << ' ' << index << ' ' << summaries.size();
    for (const auto& summary : summaries) std::cout << ' ' << summary.first << ' ' << summary.second;
    std::cout << '\n';
}

void audit(int n, int labels, const std::vector<Observation>& observations, std::clock_t limit) {
    std::vector<std::vector<int>> after(n, std::vector<int>(n + 1));
    for (int q = 0; q < n; ++q) {
        std::vector<int> deck(n);
        std::iota(deck.begin(), deck.end(), 1);
        std::reverse(deck.begin(), deck.begin() + q + 1);
        std::rotate(deck.begin(), deck.end() - 1, deck.end());
        for (int i = 0; i < n; ++i) after[q][deck[i]] = i + 1;
    }
    int base = n + 1;
    int universe = 1;
    for (int j = 0; j < labels; ++j) universe *= base;
    std::vector<int> layer{0};
    std::vector<LayerSummary> summaries;
    int prior = 0;
    for (size_t t = 0; t < observations.size(); ++t) {
        const auto& obs = observations[t];
        int next = t + 1 < observations.size() ? observations[t + 1].mask : 0;
        int entering = obs.mask & ~prior;
        int existing = obs.mask & prior;
        OutputLayer out{limit, base, obs.mask & next, obs.emitted, 0, {}, std::vector<bool>(universe)};
        try {
            if (std::clock() >= limit) throw OutOfTime{};
            for (int state : layer) {
                out.check_clock();
                std::array<int, 3> slots{};
                for (int& slot : slots) {
                    slot = state % base;
                    state /= base;
                }
                for (int action : obs.choices) {
                    int picked = -1;
                    for (int j = 0; j < labels; ++j) {
                        if (slots[j] == action + 1) picked = j;
                    }
                    int expected = obs.emitted >= 0 && (existing & (1 << obs.emitted)) ? obs.emitted : -1;
                    if (picked != expected) continue;
                    for (int j = 0; j < labels; ++j) out.post[j] = after[action][slots[j]];
                    out.expand(entering);
                }
            }
        } catch (const OutOfTime&) {
            report('C', t, summaries);
            return;
        }
        uint64_t digest = 0;
        layer.clear();
        // Ascending scan reconstructs the exact sorted next layer.
        for (int state = 0; state < universe; ++state) {
            if (!out.reachable[state]) continue;
            layer.push_back(state);
            digest += state_hash(state);
        }
        summaries.emplace_back(layer.size(), digest);
        if (layer.empty()) {
            report('N', t, summaries);
            return;
        }
        prior = obs.mask;
    }
    report('Y', observations.size(), summaries);
}

int main() {
    std::ios::sync_with_stdio(false);
    int jobs, batch_ms, case_ms;
    if (!(std::cin >> jobs >> batch_ms >> case_ms)) return 1;
    const auto batch_limit = std::clock() + std::clock_t{CLOCKS_PER_SEC} * batch_ms / 1000;
    while (jobs--) {
        int n, labels, length;
        std::cin >> n >> labels >> length;
        std::vector<Observation> rows(length);
        for (auto& row : rows) {
            int ranks;
            std::cin >> row.mask >> row.emitted >> ranks;
            row.choices.resize(ranks);
            for (auto& q : row.choices) std::cin >> q;
        }
        const auto case_limit = std::clock() + std::clock_t{CLOCKS_PER_SEC} * case_ms / 1000;
        audit(n, labels, rows, std::min(batch_limit, case_limit));
    }
    return !std::cin;
}
