// Relax shared W4 moves to the union of their card routes for a prefix proof.
#include <algorithm>
#include <array>
#include <bitset>
#include <iostream>
#include <vector>

namespace {
constexpr int MaxCards = 83;
using Slots = std::bitset<MaxCards>;

struct Interval {
    int glyph, origin, site;
    std::vector<int> rows;
};

struct Result {
    int failed_routes = 0;
    int unmatched_glyphs = 0;
    std::vector<int> implicated;

    int conflicts() const { return failed_routes + unmatched_glyphs; }
};

class Routes {
public:
    Routes() {
        int interval_count, names_count;
        std::cin >> cards >> letters >> interval_count >> names_count;
        all.reset();
        for (int p = 0; p < cards; ++p) all.set(p);
        pinned.assign(cards, all);
        for (int i = 0; i < names_count; ++i) {
            int slot, glyph;
            std::cin >> slot >> glyph;
            Slots allowed;
            allowed.set(slot);
            pinned[glyph] &= allowed;
        }
        incoming.resize(letters);
        restricted.resize(letters);
        for (int x = 0; x < letters; ++x) {
            int count;
            std::cin >> count;
            restricted[x] = count >= 0;
            if (count < 0) continue;
            for (int k = 0; k < count; ++k)
                for (int dest = 0; dest < cards; ++dest) {
                    int source;
                    std::cin >> source;
                    incoming[x][dest].set((source + 1) % cards);
                }
        }
        intervals.resize(interval_count);
        for (Interval& interval : intervals) {
            int length;
            std::cin >> interval.glyph >> interval.origin >> interval.site >> length;
            interval.rows.resize(length);
            for (int& x : interval.rows) std::cin >> x;
        }
    }

    Result evaluate(int extra_release, bool record) const {
        Result out;
        out.implicated.resize(letters);
        auto reset = pinned;
        std::vector<std::vector<const Interval*>> reset_traces(cards);
        for (const Interval& interval : intervals) {
            Slots live;
            live.set(interval.site);
            for (auto step = interval.rows.rbegin(); step != interval.rows.rend(); ++step) {
                if (live.none()) break;
                if (!restricted[*step] || *step == extra_release) {
                    live = all;
                    continue;
                }
                Slots next;
                for (int dest = 0; dest < cards; ++dest)
                    if (live[dest]) next |= incoming[*step][dest];
                live = next;
            }
            if (interval.glyph < 0) {
                if (!live[interval.origin]) {
                    ++out.failed_routes;
                    if (record) vote(out, interval);
                }
            } else {
                reset[interval.glyph] &= live;
                if (record) reset_traces[interval.glyph].push_back(&interval);
            }
        }

        std::vector<int> by_slot(cards, -1);
        for (int glyph = 0; glyph < cards; ++glyph) {
            Slots visited;
            if (!augment(glyph, reset, by_slot, visited)) {
                ++out.unmatched_glyphs;
                if (record) {
                    for (const Interval* interval : reset_traces[glyph]) vote(out, *interval);
                    for (int slot = 0; slot < cards; ++slot)
                        if (visited[slot] && by_slot[slot] >= 0)
                            for (const Interval* interval : reset_traces[by_slot[slot]])
                                vote(out, *interval);
                }
            }
        }
        return out;
    }

    void display() const {
        const Result baseline = evaluate(-1, true);
        std::cout << "{\"failed_routes\":" << baseline.failed_routes
                  << ",\"unmatched_reset_glyphs\":" << baseline.unmatched_glyphs
                  << ",\"implicated\":[";
        bool first = true;
        if (baseline.conflicts())
            for (int x = 1; x < letters; ++x) {
                if (!restricted[x] || !baseline.implicated[x]) continue;
                const int gain = baseline.conflicts() - evaluate(x, false).conflicts();
                if (!first) std::cout << ',';
                first = false;
                std::cout << '[' << x << ',' << gain << ',' << baseline.implicated[x] << ']';
            }
        std::cout << "]}\n";
    }

private:
    int cards, letters;
    Slots all;
    std::vector<Slots> pinned;
    std::vector<std::array<Slots, MaxCards>> incoming;
    std::vector<bool> restricted;
    std::vector<Interval> intervals;

    static void vote(Result& out, const Interval& interval) {
        for (int x : interval.rows) ++out.implicated[x];
    }

    bool augment(int glyph, const std::vector<Slots>& reset, std::vector<int>& by_slot,
                 Slots& visited) const {
        for (int p = 0; p < cards; ++p) {
            if (!reset[glyph][p] || visited[p]) continue;
            visited.set(p);
            if (by_slot[p] < 0 || augment(by_slot[p], reset, by_slot, visited)) {
                by_slot[p] = glyph;
                return true;
            }
        }
        return false;
    }
};
}  // namespace

int main() {
    Routes().display();
}
