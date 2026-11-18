// Root support propagation for repeated glyphs in synthetic card puzzles.
#pragma once

#include <map>

template<class Engine>
class RepeatedCardPaths {
    static constexpr int capacity = tuple_size<decltype(Engine::baseline_mask)>::value;
    using Relation = array<Mask, capacity>;
    struct Point {
        int cell;
        Mask domain;
    };
    struct Edge {
        int before, after, letter;
    };
    struct GapCheck {
        Mask start, finish;
        vector<Relation> between;
        Mask baseline_sites;
        bool baseline_exists;
    };
    struct Letter {
        vector<int> edges;
        vector<int> rows;
        Relation relation{};
        size_t initial = 0;
        size_t required_move_rejections = 0;
        size_t changed_baseline_rejections = 0;
        size_t repeated_move_rejections = 0;
    };
    struct Pair {
        Mask before, after, baseline;
    };

    Engine& solver;
    vector<Point> points;
    vector<Edge> edges;
    vector<vector<int>> gaps;
    vector<Letter> letters;
    int track_count = 0;
    int rounds = 0;
    int conditional_rounds = 0;
    uint64_t operations = 0;

    Mask sites(int i) const { return Mask(1) << i; }
    Mask step_back(Mask m) const {
        return (m >> 1) | ((m & 1) << (solver.n - 1));
    }
    Mask step_forward(Mask m) const {
        return ((m << 1) & solver.full) | (m >> (solver.n - 1));
    }
    void tick() {
        if ((++operations & 4095) == 0 && solver.elapsed() >= solver.cap) throw Stop();
    }

    void collect_tracks() {
        map<pair<int, int>, int> children;
        for (const auto& link : solver.links) children.emplace(make_pair(link.b, link.f), link.c);
        map<int, int> point_ids;
        map<pair<int, int>, int> edge_ids;
        set<vector<int>> distinct_gaps;
        for (size_t b = 0; b < solver.knowntext.size(); ++b) {
            const auto& known = solver.knowntext[b];
            vector<int> states;
            vector<vector<int>> seen(solver.n);
            for (size_t t = 0; t < known.size() && known[t] >= 0; ++t) {
                const int state = t == 0 ? solver.a : children.at({states.back(), known[t - 1]});
                states.push_back(state);
                seen.at(solver.fullcipher[b][t]).push_back(t);
            }
            for (int glyph = 0; glyph < solver.n; ++glyph) {
                const auto& times = seen[glyph];
                if (times.size() < 2) continue;
                ++track_count;
                auto point = [&](int t) {
                    const int cell = solver.ix(states[t], glyph, true);
                    auto [it, inserted] = point_ids.emplace(cell, points.size());
                    if (inserted) points.push_back({cell, solver.d[cell]});
                    return it->second;
                };
                for (size_t i = 1; i < times.size(); ++i) {
                    vector<int> gap;
                    int before = point(times[i - 1]);
                    for (int t = times[i - 1]; t < times[i]; ++t) {
                        const int after = point(t + 1);
                        auto [it, inserted] = edge_ids.emplace(make_pair(before, after), edges.size());
                        if (inserted) {
                            letters[known[t]].edges.push_back(edges.size());
                            edges.push_back({before, after, known[t]});
                        }
                        gap.push_back(it->second);
                        before = after;
                    }
                    if (distinct_gaps.insert(gap).second) gaps.push_back(std::move(gap));
                }
            }
        }
    }

    void start_rows(int x) {
        auto& letter = letters[x];
        const auto& moves = solver.sparse_rows[x];
        const Mask* domain = solver.d.data() + solver.ix(x, 0);
        Mask required = 0;
        for (int r = 0; r < solver.n; ++r) {
            if (!(domain[r] & solver.baseline_mask[r])) required |= sites(r);
        }
        for (size_t j = 0; j < moves.size(); ++j) {
            tick();
            const auto& row = moves[j];
            if (required & ~row.moved) continue;
            int k = 0;
            while (k < row.changes && (domain[row.cells[k]] & row.targets[k])) ++k;
            if (k == row.changes) letter.rows.push_back(j);
        }
        letter.initial = letter.rows.size();
    }

    static bool moved_support(const SparseRow& row, const Pair& p) {
        for (int k = 0; k < row.changes; ++k) {
            const Mask site = Mask(1) << row.cells[k];
            if ((p.after & site) && (p.before & row.targets[k])) return true;
        }
        return false;
    }

    void prune_edges(int x) {
        auto& letter = letters[x];
        vector<Pair> required;
        array<vector<Pair>, capacity> anchored;
        set<pair<Mask, Mask>> distinct;
        for (int j : letter.edges) {
            const auto& edge = edges[j];
            const Mask before = points[edge.before].domain;
            const Mask after = points[edge.after].domain;
            if (!distinct.emplace(before, after).second) continue;
            const Mask baseline = after & step_back(before);
            Pair p{before, after, baseline};
            if (!baseline) required.push_back(p);
            else if (pc(baseline) <= 4) anchored[bit(baseline)].push_back(p);
        }
        auto allows = [&](int j) {
            tick();
            const auto& row = solver.sparse_rows[x][j];
            for (const auto& p : required) {
                if (!moved_support(row, p)) {
                    ++letter.required_move_rejections;
                    return false;
                }
            }
            for (int k = 0; k < row.changes; ++k) {
                for (const auto& p : anchored[row.cells[k]]) {
                    if (!(p.baseline & ~row.moved) && !moved_support(row, p)) {
                        ++letter.changed_baseline_rejections;
                        return false;
                    }
                }
            }
            return true;
        };
        auto& rows = letter.rows;
        rows.erase(remove_if(rows.begin(), rows.end(), [&](int j) { return !allows(j); }), rows.end());
    }

    void union_rows(int x) {
        auto& letter = letters[x];
        letter.relation.fill(0);
        Mask always_moved = solver.full;
        for (int j : letter.rows) {
            tick();
            const auto& row = solver.sparse_rows[x][j];
            always_moved &= row.moved;
            for (int k = 0; k < row.changes; ++k) {
                letter.relation[row.cells[k]] |= row.targets[k];
            }
        }
        for (int r = 0; r < solver.n; ++r) {
            if (!(always_moved & sites(r))) letter.relation[r] |= solver.baseline_mask[r];
        }
    }

    bool narrow_positions(bool& changed) {
        for (const auto& edge : edges) {
            const auto& relation = letters[edge.letter].relation;
            auto& before = points[edge.before].domain;
            auto& after = points[edge.after].domain;
            Mask left = 0, right = 0;
            for (Mask m = after; m; m &= m - 1) {
                const Mask compatible = before & relation[bit(m)];
                if (!compatible) continue;
                left |= compatible;
                right |= m & -m;
            }
            if (!left) return false;
            changed |= left != before || right != after;
            before = left;
            after = right;
        }
        return true;
    }

    Mask cross(const Relation& relation, Mask before, Mask after) const {
        Mask next = 0;
        for (Mask m = after; m; m &= m - 1) {
            if (relation[bit(m)] & before) next |= m & -m;
        }
        return next;
    }

    // After a local fixed point, a single use of x has whole-gap support
    // exactly when its edge does. Multiple uses need one *same* row at all
    // x steps. Compress intervening other-letter steps into pull relations.
    GapCheck gap_check(const vector<int>& gap, const vector<int>& uses) {
        const auto& first = edges[gap[uses.front()]];
        const auto& last = edges[gap[uses.back()]];
        GapCheck check{points[first.before].domain, points[last.after].domain, {}, 0, false};
        for (size_t j = 1; j < uses.size(); ++j) {
            Relation relation{};
            auto domain = points[edges[gap[uses[j - 1]]].after].domain;
            for (Mask m = domain; m; m &= m - 1) relation[bit(m)] = m & -m;
            for (int k = uses[j - 1] + 1; k < uses[j]; ++k) {
                const auto& edge = edges[gap[k]];
                const auto& step = letters[edge.letter].relation;
                Relation next{};
                for (Mask m = points[edge.after].domain; m; m &= m - 1) {
                    next[bit(m)] = domain_union(relation.data(), step[bit(m)], solver.full);
                }
                relation = next;
            }
            check.between.push_back(relation);
        }

        // One baseline-only witness suffices for a row that leaves all of
        // this witness's x destinations unchanged.
        vector<Mask> reachable{step_back(check.start)};
        for (const auto& between : check.between) {
            reachable.push_back(step_back(cross(between, reachable.back(), solver.full)));
        }
        const Mask finish = reachable.back() & check.finish;
        if (finish) {
            Mask site = finish & -finish;
            check.baseline_exists = true;
            check.baseline_sites = site;
            for (size_t j = check.between.size(); j > 0; --j) {
                const Mask supported = check.between[j - 1][bit(step_forward(site))]
                                       & reachable[j - 1];
                site = supported & -supported;
                check.baseline_sites |= site;
            }
        }
        return check;
    }

    Mask move(const SparseRow& row, Mask before) const {
        Mask after = step_back(before) & ~row.moved;
        for (int k = 0; k < row.changes; ++k) {
            if (row.targets[k] & before) after |= sites(row.cells[k]);
        }
        return after;
    }

    bool path_support(const SparseRow& row, const GapCheck& check) const {
        if (check.baseline_exists && !(row.moved & check.baseline_sites)) return true;
        Mask after = move(row, check.start);
        for (const auto& between : check.between) {
            if (!after) return false;
            after = move(row, cross(between, after, solver.full));
        }
        return after & check.finish;
    }

    bool prune_repeated_moves() {
        vector<vector<GapCheck>> checks(solver.a);
        for (const auto& gap : gaps) {
            vector<vector<int>> uses(solver.a);
            for (size_t i = 0; i < gap.size(); ++i) uses[edges[gap[i]].letter].push_back(i);
            for (int x = 0; x < solver.a; ++x) {
                if (uses[x].size() >= 2 && letters[x].rows.size() > 1) {
                    checks[x].push_back(gap_check(gap, uses[x]));
                }
            }
        }
        bool changed = false;
        for (int x = 0; x < solver.a; ++x) {
            auto& jobs = checks[x];
            if (jobs.empty()) continue;
            stable_partition(jobs.begin(), jobs.end(), [](const auto& check) {
                return !check.baseline_exists;
            });
            auto& rows = letters[x].rows;
            const size_t initial = rows.size();
            rows.erase(remove_if(rows.begin(), rows.end(), [&](int j) {
                tick();
                const auto& row = solver.sparse_rows[x][j];
                return any_of(jobs.begin(), jobs.end(), [&](const auto& check) {
                    return !path_support(row, check);
                });
            }), rows.end());
            letters[x].repeated_move_rejections += initial - rows.size();
            changed |= rows.size() != initial;
        }
        return changed;
    }

public:
    explicit RepeatedCardPaths(Engine& solver) : solver(solver), letters(solver.a) {}

    bool filter() {
        collect_tracks();
        for (int x = 0; x < solver.a; ++x) start_rows(x);
        bool changed;
        do {
            do {
                ++rounds;
                changed = false;
                for (int x = 0; x < solver.a; ++x) {
                    auto& letter = letters[x];
                    const size_t count = letter.rows.size();
                    prune_edges(x);
                    if (letter.rows.empty()) return false;
                    changed |= letter.rows.size() != count;
                    if (!letter.edges.empty()) union_rows(x);
                }
                if (!narrow_positions(changed)) return false;
            } while (changed);
            ++conditional_rounds;
        } while (prune_repeated_moves());
        return true;
    }

    bool planted_survives() const {
        if (!solver.tracker) return false;
        for (const auto& p : points) {
            if (!(p.domain & sites(solver.truthvals[p.cell]))) return false;
        }
        for (int x = 0; x < solver.a; ++x) {
            if (none_of(letters[x].rows.begin(), letters[x].rows.end(), [&](int j) {
                const auto& row = solver.catalogue[x][j];
                for (int r = 0; r < solver.n; ++r) {
                    if ((row[r] + 1) % solver.n != solver.truthvals[solver.ix(x, r)]) return false;
                }
                return true;
            })) return false;
        }
        return true;
    }

    bool install() {
        for (int x = 0; x < solver.a; ++x) {
            const auto& kept = letters[x].rows;
            auto& catalogue = solver.catalogue[x];
            auto& sparse = solver.sparse_rows[x];
            if (kept.size() == catalogue.size()) continue;
            for (size_t i = 0; i < kept.size(); ++i) {
                const size_t j = kept[i];
                if (j == i) continue;
                catalogue[i] = std::move(catalogue[j]);
                sparse[i] = sparse[j];
            }
            catalogue.resize(kept.size());
            sparse.resize(kept.size());
            solver.changed(x);
        }
        for (const auto& p : points) {
            if (!solver.reduce(p.cell, p.domain)) return false;
        }
        return solver.propagate();
    }

    void stats(ostream& out, bool consistent, bool include_rows) const {
        out << "{\"consistent\":" << (consistent ? "true" : "false")
            << ",\"tracks\":" << track_count << ",\"points\":" << points.size()
            << ",\"edges\":" << edges.size() << ",\"gaps\":" << gaps.size()
            << ",\"rounds\":" << rounds << ",\"conditional_rounds\":" << conditional_rounds
            << ",\"letters\":[";
        for (int x = 0; x < solver.a; ++x) {
            if (x) out << ',';
            const auto& row = letters[x];
            out << "{\"initial\":" << row.initial << ",\"retained\":" << row.rows.size()
                << ",\"edges\":" << row.edges.size()
                << ",\"required_move_rejections\":" << row.required_move_rejections
                << ",\"changed_baseline_rejections\":" << row.changed_baseline_rejections
                << ",\"repeated_move_rejections\":" << row.repeated_move_rejections;
            if (include_rows) {
                out << ",\"rows\":[";
                for (size_t i = 0; i < row.rows.size(); ++i) {
                    if (i) out << ',';
                    const auto& values = solver.catalogue[x][row.rows[i]];
                    out << '[';
                    for (int r = 0; r < solver.n; ++r) {
                        if (r) out << ',';
                        out << values[r];
                    }
                    out << ']';
                }
                out << ']';
            }
            out << '}';
        }
        out << "],\"truth_survives\":";
        if (solver.tracker) out << (consistent && planted_survives() ? "true" : "false");
        else out << "null";
        out << "}\n";
    }
};

template<class Engine>
bool jp1425_root(Engine& solver, bool install) {
    RepeatedCardPaths<Engine> filter(solver);
    const bool consistent = filter.filter();
    ofstream report(solver.out + ".joint.json");
    filter.stats(report, consistent, solver.n == 7);
    return consistent && (!install || filter.install());
}
