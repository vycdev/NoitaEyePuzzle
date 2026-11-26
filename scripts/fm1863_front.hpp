// The front shapes do not depend on which card was read. First project
// onto labels with adjacent repeats, then fill in the other labels.
struct FrontProjection {
    Exact& exact;
    const int n, length, choices;
    const Pattern& pattern;
    Positions active{};
    std::array<std::array<SiteSet, max_length>, max_length> allowed{};
    std::array<int, max_length> shapes{}, readers{};
    std::array<std::vector<int>, max_length> times;
    const int classes;

    explicit FrontProjection(Exact& model)
        : exact(model), n(model.n), length(model.length), choices(model.choices),
          pattern(model.pattern),
          classes(1 + *std::max_element(pattern.begin(), pattern.begin() + length)) {
        for (int t = 0; t + 1 < length; ++t)
            if (pattern[t] == pattern[t + 1]) active[pattern[t]] = true;
        SiteSet double_sites;
        for (int r = 0; r < n; ++r) {
            for (int s = 0; s < choices; ++s) {
                int delta = exact.mod(exact.actions[s].push[r] - r);
                if (delta != 1 && delta != n - 1) double_sites.set(r);
            }
        }
        for (int t = 0; t < length; ++t) times[pattern[t]].push_back(t);
        for (int k = 0; k < classes; ++k) {
            allowed[k][length - 1].set();
            if (!active[k]) continue;
            for (int t = length - 2; t >= 0; --t) {
                if (allowed[k][t + 1].all()) {
                    allowed[k][t].set();
                } else {
                    for (int r = 0; r < n; ++r)
                        for (int s = 0; s < choices; ++s)
                            if (allowed[k][t + 1][exact.actions[s].push[r]]) {
                                allowed[k][t].set(r);
                                break;
                            }
                }
                if (pattern[t] == k && pattern[t + 1] == k) allowed[k][t] &= double_sites;
            }
        }
    }

    bool project(int t, const Positions& positions) {
        ++exact.nodes;
        if (t == length) return exact.fits_bank();
        const int label = pattern[t];
        auto step = [&](const Positions& placed) {
            std::array<Positions, 32> seen{};
            int distinct = 0;
            for (int s = 0; s < choices; ++s) {
                Positions next = placed;
                bool reaches = true;
                for (int k = 0; k < classes; ++k) {
                    if (placed[k] < 0) continue;
                    next[k] = exact.actions[s].push[placed[k]];
                    if (t + 1 < length && !allowed[k][t + 1][next[k]]) reaches = false;
                }
                if (!reaches || std::find(seen.begin(), seen.begin() + distinct, next) != seen.begin() + distinct)
                    continue;
                seen[distinct++] = next;
                shapes[t] = s;
                if (project(t + 1, next)) return true;
            }
            return false;
        };
        if (!active[label]) return step(positions);
        const bool found = positions[label] >= 0;
        int lower = found ? positions[label] : 0, upper = found ? lower + 1 : n;
        for (int r = lower; r < upper; ++r) {
            if (exact.blocked[r] || !allowed[label][t][r]) continue;
            if (!found && std::find(positions.begin(), positions.end(), r) != positions.end())
                continue;
            Positions placed = positions;
            placed[label] = r;
            readers[t] = r;
            exact.place_reader(r, 1);
            bool worked = step(placed);
            exact.place_reader(r, -1);
            if (worked) return true;
        }
        return false;
    }

    bool add_other_labels() {
        std::array<Row, max_length> charts{};
        std::iota(charts[0].begin(), charts[0].begin() + n, 0);
        for (int t = 1; t < length; ++t)
            for (int p = 0; p < n; ++p)
                charts[t][p] = exact.actions[shapes[t - 1]].push[charts[t - 1][p]];

        SiteSet named;
        std::vector<int> other;
        for (int k = 0; k < classes; ++k) {
            if (!active[k]) {
                other.push_back(k);
                continue;
            }
            int t = times[k].front();
            auto found = std::find(charts[t].begin(), charts[t].begin() + n, readers[t]);
            if (found == charts[t].begin() + n) throw std::runtime_error("bad front chart");
            int p = static_cast<int>(found - charts[t].begin());
            if (named[p]) throw std::runtime_error("duplicate front identity");
            named.set(p);
            for (int u : times[k]) {
                if (charts[u][p] != readers[u] || exact.blocked[readers[u]])
                    throw std::runtime_error("bad front witness");
                exact.place_reader(readers[u], 1);
            }
        }
        std::stable_sort(other.begin(), other.end(), [&](int a, int b) {
            return times[a].size() > times[b].size();
        });
        std::array<std::vector<std::vector<int>>, max_length> candidates;
        for (int label : other) {
            candidates[label].resize(n);
            for (int p = 0; p < n; ++p) {
                if (named[p]) continue;
                SiteSet visited;
                std::vector<int> sites;
                for (int t : times[label]) {
                    int r = charts[t][p];
                    if (exact.blocked[r] || visited[exact.mod(r - 1)] || visited[exact.mod(r + 1)]) break;
                    if (!visited[r]) sites.push_back(r);
                    visited.set(r);
                    if (t == times[label].back()) candidates[label][p] = std::move(sites);
                }
            }
        }
        auto fill = [&](auto&& self, size_t depth) -> bool {
            if (depth == other.size()) return exact.fits_bank();
            for (int p = 0; p < n; ++p) {
                const auto& sites = candidates[other[depth]][p];
                if (named[p] || sites.empty() || std::any_of(sites.begin(), sites.end(),
                                                           [&](int r) { return exact.blocked[r]; }))
                    continue;
                named.set(p);
                for (int r : sites) exact.place_reader(r, 1);
                bool worked = self(self, depth + 1);
                for (int r : sites) exact.place_reader(r, -1);
                named.reset(p);
                if (worked) return true;
            }
            return false;
        };
        const bool result = fill(fill, 0);
        for (int k = 0; k < classes; ++k)
            if (active[k])
                for (int t : times[k]) exact.place_reader(readers[t], -1);
        return result;
    }
};

int Exact::front_status() {
    FrontProjection solver(*this);
    if (std::none_of(solver.active.begin(), solver.active.end(), [](int a) { return a != 0; }))
        return 0;
    Positions positions;
    positions.fill(-1);
    if (!solver.project(0, positions)) return -1;
    return solver.add_other_labels() ? 1 : 0;
}
