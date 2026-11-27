    // A parent node is a fixed point. Its immutable domains and origin masks
    // are the rollback trail; a child queues only the dependents it invalidates.
    std::ostream& aq_events;
    std::vector<int> aq_rank;
    AjState aq_toy_root;
    size_t aq_reset_mark = 0;
    uint64_t aq_trial = 0, aq_parent = 0, aq_latest_check = 0;
    uint64_t aq_queue_revisions = 0, aq_touch_revisions = 0, aq_reset_revisions = 0;
    uint64_t aq_comparisons = 0, aq_audited_bindings = 0, aq_changed_domains = 0;
    enum AqCheck { Backward, Propagation, Replay, Learned, AqChecks };
    AqCheck aq_check_kind = Backward;
    std::array<std::map<uint64_t, uint64_t>, AqChecks> aq_latency;
    std::array<uint64_t, AqChecks> aq_direct{};

    bool aq_search() const { return aj_mode == 1 || aj_mode == 4; }

    struct AqQueue {
        std::set<int> relations;
        std::set<int> touches;
        bool reset = false;
    };

    void aq_row_changed(AqQueue& queue, int x, bool arcs_changed) {
        for (int index : aj_by_row[x]) queue.relations.insert(aq_rank[index]);
        if (arcs_changed)
            for (int id : touch_at_row[x]) queue.touches.insert(id);
    }

    void aq_origin_changed(AqQueue& queue, int glyph) {
        queue.reset = true;
        for (int index : aj_by_glyph[glyph]) queue.relations.insert(aq_rank[index]);
    }

    bool aq_touch(int id, AjState& state, std::vector<AjOptions>& options, AqQueue& queue) {
        ++aq_touch_revisions;
        int owner = -1;
        Mask candidates = 0;
        for (int cell : touches[id]) {
            const int x = cell / n, p = cell % n;
            if (!(options[x][p] & ~bit(p))) continue;
            if (!(options[x][p] & bit(p))) return true;
            if (owner >= 0 && owner != x) return true;
            owner = x;
            candidates |= bit(p);
        }
        if (owner < 0) return false;
        auto& domain = state.domains[owner];
        std::vector<AjMove> keep;
        for (AjMove move : domain->values) {
            if (stop()) return false;
            if (aj_support(move) & candidates) keep.push_back(move);
        }
        if (keep.empty()) return false;
        if (keep.size() != domain->values.size()) {
            domain = aj_make_domain(std::move(keep));
            const bool arcs_changed = options[owner] != domain->options;
            options[owner] = domain->options;
            aq_row_changed(queue, owner, arcs_changed);
        }
        return true;
    }

    bool aq_propagate(AjState& state, int changed_row, size_t new_resets) {
        AqQueue queue;
        if (changed_row >= 0) aq_row_changed(queue, changed_row, true);
        for (size_t i = new_resets; i < reset_trail.size(); ++i) {
            const int p = reset_trail[i], glyph = reset[p];
            const Mask before = state.origins[glyph];
            state.origins[glyph] &= bit(p);
            if (!state.origins[glyph]) return false;
            if (state.origins[glyph] != before) aq_origin_changed(queue, glyph);
        }
        if (!queue.reset && queue.relations.empty() && queue.touches.empty()) return true;
        auto options = aj_options(state);
        while (queue.reset || !queue.touches.empty() || !queue.relations.empty()) {
            if (stop()) return false;
            if (queue.reset) {
                ++aq_reset_revisions;
                queue.reset = false;
                const auto previous = state.origins;
                if (!aj_reset(state)) return false;
                for (int glyph = 0; glyph < n; ++glyph)
                    if (state.origins[glyph] != previous[glyph]) aq_origin_changed(queue, glyph);
            } else if (!queue.touches.empty()) {
                const int id = *queue.touches.begin();
                queue.touches.erase(queue.touches.begin());
                if (!aq_touch(id, state, options, queue)) return false;
            } else {
                const int index = aj_exact_order[*queue.relations.begin()];
                queue.relations.erase(queue.relations.begin());
                ++aq_queue_revisions;
                const auto before = state.domains;
                const int glyph = routes[index].reset_glyph;
                const Mask origins = glyph < 0 ? 0 : state.origins[glyph];
                if (!aj_revise(index, state, options)) return false;
                for (int x : aj_relations_rows[index]) {
                    if (before[x] == state.domains[x]) continue;
                    const bool arcs_changed = options[x] != state.domains[x]->options;
                    options[x] = state.domains[x]->options;
                    aq_row_changed(queue, x, arcs_changed);
                }
                if (glyph >= 0 && origins != state.origins[glyph]) aq_origin_changed(queue, glyph);
            }
        }
        return true;
    }

    // Exhaust the finite relation on the tiny test puzzles. This oracle
    // starts from the root with every live binding reinstalled and scans
    // every constraint to closure, independently of the queue and its arcs.
    bool aq_full_relation(int index, AjState& state) {
        const Route& route = routes[index];
        std::vector<int> scope = route.actions;
        std::sort(scope.begin(), scope.end());
        scope.erase(std::unique(scope.begin(), scope.end()), scope.end());
        std::vector<std::set<AjMove>> supported(a);
        std::vector<AjMove> chosen(a);
        Mask origins = 0;
        const auto try_tuple = [&](auto& self, size_t depth) -> void {
            if (depth < scope.size()) {
                const int x = scope[depth];
                for (AjMove move : state.domains[x]->values) {
                    chosen[x] = move;
                    self(self, depth + 1);
                }
                return;
            }
            int p = route.target;
            for (auto x = route.actions.rbegin(); x != route.actions.rend(); ++x)
                p = (aj_pull(chosen[*x], p) + 1) % n;
            if (!(aj_origins(route, state) & bit(p))) return;
            origins |= bit(p);
            for (int x : scope) supported[x].insert(chosen[x]);
        };
        try_tuple(try_tuple, 0);
        if (!origins) return false;
        if (route.start < 0) state.origins[route.reset_glyph] = origins;
        for (int x : scope) {
            auto& domain = state.domains[x];
            if (supported[x].size() == domain->values.size()) continue;
            std::vector<AjMove> keep;
            for (AjMove move : domain->values) if (supported[x].contains(move)) keep.push_back(move);
            domain = aj_make_domain(std::move(keep));
        }
        return true;
    }

    bool aq_full_propagate(AjState& state) {
        for (;;) {
            const AjState before = state;
            if (!aj_reset(state)) return false;
            for (int index : aj_exact_order)
                if (!aq_full_relation(index, state)) return false;
            auto options = aj_options(state);
            AqQueue discarded;
            for (int id = 0; id < int(touches.size()); ++id)
                if (!aq_touch(id, state, options, discarded)) return false;
            if (before.origins == state.origins && before.domains == state.domains) return true;
        }
    }

    void aq_compare(const AjState& current, bool viable) {
        if (aj_mode != 4 || capped) return;
        AjState full = aq_toy_root;
        bool full_ok = true;
        for (int x = 0; x < a; ++x) {
            const Row& row = rows[x];
            if (!row.support_level && !row.move_level) continue;
            auto& domain = full.domains[x];
            const AjMove exact = aj_encode(row.selected, row.chosen);
            std::vector<AjMove> values;
            for (AjMove value : domain->values) {
                if (aj_set(value) == aj_set_code(row.selected) && (!row.move_level || value == exact))
                    values.push_back(value);
            }
            full_ok &= !values.empty();
            domain = aj_make_domain(std::move(values));
        }
        const uint64_t saved_touch_revisions = aq_touch_revisions;
        full_ok = full_ok && aq_full_propagate(full);
        aq_touch_revisions = saved_touch_revisions;
        assert(!capped && full_ok == viable);
        if (viable) {
            assert(full.origins == current.origins);
            for (int x = 0; x < a; ++x)
                assert(full.domains[x]->values == current.domains[x]->values);
        }
        ++aq_comparisons;
    }

    void aq_after_root() {
        aq_rank.resize(routes.size());
        for (int p = 0; p < int(aj_exact_order.size()); ++p) aq_rank[aj_exact_order[p]] = p;
        aq_reset_mark = reset_trail.size();
        if (aj_mode == 4 && aj_root_ok) {
            aq_toy_root = aj_state;
            aq_compare(aj_state, true);
        }
        if (!aj_root_ok || aj_mode != 2) return;
        // Only the explicit audit invocation receives a known key.
        AjState audit = aj_state;
        if (!aj_reference.empty()) {
            for (int x = 0; x < a; ++x) {
                if (rows[x].policy != -1 || audit.domains[x]->values.size() == 1) continue;
                const AjMove value = aj_encode(aj_reference[x], n);
                audit.domains[x] = aj_make_domain({value});
                if (!aq_propagate(audit, x, aq_reset_mark)) {
                    assert(capped && "Queue rejected a planted binding");
                    return;
                }
                aj_audit(audit);
                ++aq_audited_bindings;
            }
        }
        for (int x = 0; x < a; ++x) {
            const auto& values = aj_state.domains[x]->values;
            if (rows[x].policy != -1 || values.size() > 64) continue;
            for (AjMove move : values) {
                aq_events << "H " << x;
                for (int p = 0; p < n; ++p) aq_events << ' ' << aj_pull(move, p);
                aq_events << '\n';
            }
        }
    }

    void aq_refute(AqCheck kind) {
        if (!aq_search()) return;
        aq_check_kind = kind;
        ++aq_latest_check;
        ++aq_direct[kind];
    }

    struct AqTrial {
        uint64_t id, parent, check_mark;
    };

    AqTrial aq_begin_binding(int x, bool full) {
        const AqTrial trial{++aq_trial, aq_parent, aq_latest_check};
        aq_parent = trial.id;
        aq_events << "B " << trial.id << ' ' << trial.parent << ' ' << x << ' '
                  << full << ' ' << depth << '\n';
        return trial;
    }

    void aq_end_binding(AqTrial trial, const Result& result) {
        aq_parent = trial.parent;
        const uint64_t later = aq_trial - trial.id;
        if (result.found || interrupted() || witness_stop()) {
            aq_events << "E " << trial.id << ' ' << later << ' '
                      << (result.found ? "found" : "interrupted") << '\n';
            return;
        }
        const AqCheck check = trial.check_mark == aq_latest_check ? Backward : aq_check_kind;
        ++aq_latency[check][later];
        aq_events << "E " << trial.id << ' ' << later << ' ' << int(check) << '\n';
    }

    void aq_snapshot(const AjState& saved, int x, bool viable, uint64_t revisions) {
        aq_events << "P " << aq_parent << ' ' << x << ' ' << viable << ' '
                  << (aq_queue_revisions - revisions);
        for (int row = 0; row < a; ++row) {
            const auto& domain = aj_state.domains[row];
            if (domain != saved.domains[row] || row == x) {
                aq_events << ' ' << row << ':' << domain->sets << ':' << domain->values.size();
                ++aq_changed_domains;
            }
        }
        aq_events << '\n';
    }

    template<class Resume>
    Result aq_bound(int x, uint32_t set, const AjMove* move, Resume resume) {
        int changed = -1;
        AjState saved = aj_state;
        if (x >= 0) {
            const auto& domain = aj_state.domains[x];
            const auto [first, last] = aj_equal_range(domain->values, set);
            std::vector<AjMove> values;
            if (!move) values.assign(first, last);
            else if (std::find(first, last, *move) != last) values.push_back(*move);
            if (values.size() != domain->values.size()) {
                aj_state.domains[x] = aj_make_domain(std::move(values));
                changed = x;
                ++aj_bindings;
            }
        }
        const size_t mark = aq_reset_mark;
        const uint64_t revisions = aq_queue_revisions;
        const bool viable = (x < 0 || !aj_state.domains[x]->values.empty()) &&
                            aq_propagate(aj_state, changed, mark);
        aq_compare(aj_state, viable);
        aq_reset_mark = reset_trail.size();
        if (x >= 0 || aq_reset_mark != mark) aq_snapshot(saved, x, viable, revisions);
        Result result;
        if (viable) result = resume();
        else if (!capped) {
            ++aj_failures;
            aq_refute(Propagation);
            result.conflict = aj_context(depth);
        }
        aj_state = std::move(saved);
        aq_reset_mark = mark;
        if (x < 0 && reset_trail.size() != mark) aq_events << "U " << aq_parent << '\n';
        return result;
    }

    void aq_write(std::ostream& out) const {
        out << ",\"arcqueue\":{\"queue_revisions\":" << aq_queue_revisions
            << ",\"touch_revisions\":" << aq_touch_revisions << ",\"reset_revisions\":" << aq_reset_revisions
            << ",\"trial_bindings\":" << aq_trial << ",\"domain_records\":" << aq_changed_domains
            << ",\"full_recomputations\":" << aq_comparisons
            << ",\"audited_planted_bindings\":" << aq_audited_bindings << ",\"direct_conflicts\":";
        array_json(out, aq_direct);
        out << ",\"latency\":[";
        for (int k = 0; k < AqChecks; ++k) {
            if (k) out << ',';
            out << '{';
            const char* sep = "";
            for (const auto& [later, count] : aq_latency[k]) {
                out << sep << '"' << later << "\":" << count;
                sep = ",";
            }
            out << '}';
        }
        out << "]}";
    }
