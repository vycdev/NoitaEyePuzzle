// Reader constraints and same-glyph ordering for the L1249 puzzle.
#pragma once

struct ReaderEvidence {
    struct Observation { int state, letter, glyph, time; };
    struct Relation { int a, b; Mask differences; };
    vector<Observation> observations;
    vector<pair<int, int>> after_emission;  // successor state, emitted glyph
    vector<Relation> shifts;
    bool consistent = true;
    int n, a;
    Mask full;
    vector<int> votes;
    vector<double> prior;

    ReaderEvidence(int n, int a, int states, const vector<Link>& links,
                   const vector<vector<pair<int,int>>>& by_letter)
        : n(n), a(a), full((Mask(1) << n)-1), votes(a*a*n), prior(a*n) {
        vector<int> representative(states), offset(states),
                    time(states);
        vector<array<int,32>> successor(states);
        for (auto& row : successor) row.fill(-1);
        iota(representative.begin(), representative.end(), 0);
        for (const auto& edge : links) {
            int u = edge.b-a, v = edge.c-a;
            time[v] = time[u]+1;
            successor[u][edge.f] = v;
            if (edge.f == 0) {
                representative[v] = representative[u];
                offset[v] = (offset[u]+1)%n;
            }
        }

        vector<vector<Observation>> groups(states);
        set<tuple<int,int,int>> seen;
        for (int x = 0; x < a; ++x) {
            for (auto [state, glyph] : by_letter[x]) {
                if (!seen.emplace(state, x, glyph).second) continue;
                Observation obs{state, x, glyph, time[state]};
                observations.push_back(obs);
                groups[representative[state]].push_back(obs);
                int next = successor[state][x];
                if (next >= 0) after_emission.emplace_back(next, glyph);
            }
        }
        vector<Mask> relations(a*a, full);
        for (const auto& group : groups) {
            for (size_t i = 0; i < group.size(); ++i) {
                for (size_t j = i+1; j < group.size(); ++j) {
                    auto left = group[i], right = group[j];
                    if (left.letter > right.letter) swap(left, right);
                    int delta = (offset[left.state]-offset[right.state]+n)%n;
                    Mask required = Mask(1) << delta;
                    bool equal = left.glyph == right.glyph;
                    if (left.letter == right.letter) {
                        consistent &= equal == (delta == 0);
                    } else {
                        Mask& allowed = relations[left.letter*a+right.letter];
                        allowed &= equal ? required : full & ~required;
                        consistent &= allowed != 0;
                    }
                }
            }
        }
        for (int x = 0; x < a; ++x)
            for (int y = x+1; y < a; ++y)
                if (relations[x*a+y] != full) shifts.push_back({x, y, relations[x*a+y]});
    }

    int vote(int x, int y, int delta) const { return votes[(x*a+y)*n+delta]; }

    void vote_returns(const vector<Link>& links, bool unsound = false) {
        vector<int> parent;
        for (const auto& edge : links) {
            int u = edge.b-a, v = edge.c-a;
            if (int(parent.size()) <= v) parent.resize(v+1, -1);
            parent[v] = u;
        }
        auto ancestor = [&](int u, int v, int gap) {
            while (gap--) v = parent[v];
            return u == v;
        };
        // Each distinct observed pair counts once. The earliest eight reset
        // emissions can also vote across paths whose known openings diverge.
        for (const auto& early : observations) {
            for (const auto& later : observations) {
                int gap = later.time-early.time;
                if (early.glyph != later.glyph || early.letter == later.letter || gap <= 0 || gap >= n)
                    continue;
                const bool same_path = ancestor(early.state, later.state, gap);
                const int weight = same_path ? n+1-gap : max(0, 8-later.time);
                if (!weight) continue;
                int x = early.letter, y = later.letter;
                votes[(x*a+y)*n+n-gap] += weight;
                votes[(y*a+x)*n+gap] += weight;
                // Deliberately wrong positive control, enabled only in toy checks.
                if (unsound && same_path) shifts.push_back({x, y, Mask(1) << (n-gap)});
            }
        }
    }

    bool filter_shifts(vector<Mask>& domains) const {
        if (!consistent) return false;
        for (auto [x, y, differences] : shifts) {
            Mask left = 0, right = 0;
            for (Mask sites = domains[x]; sites; sites &= sites-1) {
                int r = bit(sites);
                Mask allowed = ((differences << r) | (differences >> (n-r))) & full;
                Mask hits = allowed & domains[y];
                if (!hits) continue;
                left |= Mask(1) << r;
                right |= hits;
            }
            domains[x] = left;
            domains[y] = right;
            if (!left || !right) return false;
        }
        return true;
    }

    void rank_root(const vector<Mask>& domains) {
        // Damped max-sum provides an input-only fallback when few readers
        // have been bound. The messages are scores, never domain constraints.
        vector<double> messages(a*a*n), updated(messages.size()), incoming(a*n);
        auto index = [&](int x, int y, int r) { return (x*a+y)*n+r; };
        auto total = [&] {
            fill(incoming.begin(), incoming.end(), 0);
            for (int x = 0; x < a; ++x)
                for (int y = 0; y < a; ++y)
                    for (int r = 0; r < n; ++r)
                        incoming[y*n+r] += messages[index(x,y,r)];
        };
        vector<pair<int,int>> edges;
        for (int x = 0; x < a; ++x)
            for (int y = 0; y < a; ++y)
                if (any_of(votes.begin()+index(x,y,0), votes.begin()+index(x,y,0)+n,
                           [](int count){return count > 0;}))
                    edges.emplace_back(x,y);
        for (int pass = 0; pass < 12; ++pass) {
            total();
            for (auto [x,y] : edges) {
                double peak = -1e100;
                for (int s = 0; s < n; ++s) {
                    double best = -1e100;
                    for (Mask sites = domains[x]; sites; sites &= sites-1) {
                        int r = bit(sites);
                        double score = incoming[x*n+r]-messages[index(y,x,r)]
                            + vote(x,y,(s-r+n)%n);
                        best = max(best, score);
                    }
                    updated[index(x,y,s)] = best;
                    if (domains[y] & (Mask(1) << s)) peak = max(peak, best);
                }
                for (int s = 0; s < n; ++s)
                    updated[index(x,y,s)] =
                        .5*messages[index(x,y,s)] + .5*(updated[index(x,y,s)]-peak);
            }
            messages.swap(updated);
        }
        total();
        prior = std::move(incoming);
    }

    int bound_score(int x, int r, const vector<int>& bound) const {
        int score = 0;
        for (int y = 0; y < a; ++y)
            if (bound[y] >= 0) score += vote(y,x,(r-bound[y]+n)%n);
        return score;
    }

    pair<int,double> score(int x, int r, const vector<int>& bound) const {
        return {bound_score(x,r,bound), prior[x*n+r]};
    }
};
