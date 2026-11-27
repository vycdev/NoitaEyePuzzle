    // These masks encode necessary conditions for one relaxed path. The
    // watched trace search still checks the exact prefix for each tuple.
    struct JointPattern {
        std::array<Mask, 3> required{}, forbidden{};
        auto operator<=>(const JointPattern&) const = default;
    };

    using JointTuple = std::array<Mask, 3>;
    using JointWidths = std::array<int, 3>;
    static constexpr int JointThreshold = 4;
    static constexpr uint64_t JointPatternLimit = 100'000;
    bool joint_detecting = false, joint_pending = false, joint_tuple_passed = false;
    bool joint_fallback = false;
    int joint_focus = -1, joint_level = 0, joint_last_failure = -1, joint_repeat = 0;
    int joint_cost = -1, joint_read_cost = -1;
    uint64_t joint_path_states = 0, joint_patterns = 0, joint_tuples = 0, joint_prefix_passes = 0;
    std::vector<int> joint_rows;
    std::array<Needs, 3> joint_needs;

    std::vector<int> focus_rows(int index) const {
        std::vector<int> selected;
        const auto& actions = routes[index].actions;
        for (auto it = actions.rbegin(); it != actions.rend(); ++it) {
            const int x = *it;
            if (rows[x].policy != -1 || std::find(selected.begin(), selected.end(), x) != selected.end())
                continue;
            selected.push_back(x);
            if (selected.size() == 3) break;
        }
        return selected;
    }

    void observe_frontier_failure(int index) {
        if (!joint_detecting || joint_pending || witnesses || index != max_static) return;
        if (joint_last_failure != index) {
            joint_repeat = 0;
            joint_last_failure = index;
        }
        if (++joint_repeat != JointThreshold) return;
        joint_rows = focus_rows(index);
        if (joint_rows.empty()) return;
        joint_focus = index;
        joint_pending = true;
    }

    void choose_test_focus() {
        // Exercise the same enumerator before the detector would fire on
        // small exhaustive cases. The production setting never takes this path.
        for (int index = 0; index < int(routes.size()); ++index) {
            auto selected = focus_rows(index);
            if (selected.size() <= joint_rows.size()) continue;
            joint_rows = std::move(selected);
            joint_focus = index;
            if (joint_rows.size() == 3) break;
        }
    }

    void joint_trace(const Route& route, const Points& joint_index, int clock, int pos,
                     JointPattern pattern, std::set<JointPattern>& patterns) {
        if (joint_fallback || stop()) return;
        if (++joint_path_states > JointPatternLimit) {
            joint_fallback = true;
            return;
        }
        if (clock < 0) {
            if (route.start < 0 || pos == route.start) patterns.insert(pattern);
            return;
        }
        const int x = route.actions[clock], j = joint_index[x];
        const Mask prior = route.reachable[clock];
        Mask predecessors = (prior >> 1) | ((prior & 1) << (n - 1));
        const int known = rows[x].source(pos);
        predecessors &= known >= 0 ? bit(known) : rows[x].allowed[pos];
        for (; predecessors && !joint_fallback && !capped; predecessors &= predecessors - 1) {
            const int source = first(predecessors);
            JointPattern edge = pattern;
            if (j >= 0) {
                if (source == pos) edge.forbidden[j] |= bit(pos);
                else edge.required[j] |= bit(pos) | bit(source);
                if ((edge.required[j] & edge.forbidden[j]) || count(edge.required[j]) > 4) continue;
            }
            joint_trace(route, joint_index, clock - 1, forward(source), edge, patterns);
        }
    }

    bool earlier_pattern(const std::vector<JointPattern>& patterns, size_t index, const JointTuple& tuple) const {
        for (size_t p = 0; p < index; ++p) {
            bool covered = true;
            for (size_t j = 0; j < joint_rows.size(); ++j)
                covered &= !(patterns[p].required[j] & ~tuple[j]) && !(patterns[p].forbidden[j] & tuple[j]);
            if (covered) return true;
        }
        return false;
    }

    void try_joint(const JointTuple& tuple) {
        const size_t watches = watch_trail.size(), resets = reset_trail.size();
        joint_level = new_level();
        ++joint_tuples;
        joint_tuple_passed = false;
        for (size_t j = 0; j < joint_rows.size(); ++j) {
            Row& row = rows[joint_rows[j]];
            assert(!row.support_level && !row.move_level);
            row.support_level = joint_level;
            row.selected = tuple[j];
            ++support_trials;
        }
        trace_joint_tuple(tuple);
        rollback_watches(watches);
        rollback_reset(resets);
        for (int x : joint_rows) {
            assert(!rows[x].move_level);
            rows[x].support_level = 0;
            rows[x].selected = 0;
        }
        joint_level = 0;
        --depth;
    }

    Result read_joint_prefix() {
        if (route_watches[joint_focus].cell == -1) return static_read(0);
        const Route& route = routes[joint_focus];
        if (route.reset_glyph >= 0 && route.start >= 0) consulted |= bit(route.start);
        return match(joint_focus, 0, -1, int(route.actions.size()) - 1, route.target, route.start, {}, true);
    }

    void trace_joint_tuple(const JointTuple& tuple) {
        Result result;
        const uint64_t before = witnesses;
        for (size_t j = 0; j < joint_rows.size(); ++j) {
            const int x = joint_rows[j];
            decision[joint_level] = {x, tuple[j], -1};
            if (learned_conflict(joint_level, result.conflict)) return;
            if (!update_row_watches(x, all ^ tuple[j], result.conflict)) {
                remember(result);
                return;
            }
        }
        result = read_joint_prefix();
        remember(result);
        if (witnesses > before && joint_read_cost < 0) joint_read_cost = joint_cost;
    }

    bool joint_sets(const std::vector<JointPattern>& patterns, size_t index, const JointWidths& widths,
                    JointTuple& tuple, size_t j) {
        if (stop()) return false;
        if (j == joint_rows.size()) {
            // A tuple may support several relaxed paths. Its full trial
            // already covers them all, so take the first compatible mask.
            if (!earlier_pattern(patterns, index, tuple)) try_joint(tuple);
            return !stop();
        }
        const auto& pattern = patterns[index];
        const Mask required = pattern.required[j], forbidden = pattern.forbidden[j];
        const int x = joint_rows[j], extra = widths[j] - count(required);
        if (extra < 0 || extra > n - count(required | forbidden)) return true;
        const auto visit = [&](Mask support) {
            if (stop()) return false;
            if (!viable_support(rows[x], support, joint_needs[j])) return true;
            tuple[j] = support;
            return joint_sets(patterns, index, widths, tuple, j + 1);
        };
        if (rows[x].pool.empty())
            return extend_support(required, all & ~(required | forbidden), extra, visit);
        for (Mask support : rows[x].pool) {
            if (count(support) != widths[j] || (required & ~support) || (support & forbidden)) continue;
            if (!visit(support)) return false;
        }
        return true;
    }

    bool joint_widths(const std::vector<JointPattern>& patterns, JointWidths& widths, size_t j, int left) {
        if (j == joint_rows.size()) {
            if (left) return true;
            JointTuple tuple{};
            for (size_t index = 0; index < patterns.size(); ++index)
                if (!joint_sets(patterns, index, widths, tuple, 0)) return false;
            return true;
        }
        for (int width : {0, 2, 3, 4}) {
            if (width > left) break;
            widths[j] = width;
            if (!joint_widths(patterns, widths, j + 1, left - width)) return false;
        }
        return true;
    }

    void joint_search() {
        assert(!depth && joint_focus >= 0 && !joint_rows.empty());
        Points joint_index;
        joint_index.fill(-1);
        JointPattern root;
        for (size_t j = 0; j < joint_rows.size(); ++j) {
            const int x = joint_rows[j];
            assert(!rows[x].support_level && !rows[x].move_level);
            joint_index[x] = int(j);
            joint_needs[j] = support_needs(x, -1, all, {});
            if (!joint_needs[j].possible) return;
            root.required[j] = joint_needs[j].required;
            root.forbidden[j] = all ^ joint_needs[j].eligible;
        }
        const Route& route = routes[joint_focus];
        std::set<JointPattern> masks;
        joint_trace(route, joint_index, int(route.actions.size()) - 1, route.target, root, masks);
        if (capped) return;
        if (joint_fallback) {
            masks.clear();
            masks.insert(root);
        }
        joint_patterns = masks.size();
        const std::vector<JointPattern> patterns(masks.begin(), masks.end());
        JointWidths widths{};
        for (joint_cost = 0; joint_cost <= int(4 * joint_rows.size()); ++joint_cost)
            if (!joint_widths(patterns, widths, 0, joint_cost)) break;
    }

    void write_joint(std::ostream& receipt) {
        receipt << ",\"joint\":{\"mode\":" << joint_mode << ",\"threshold\":" << JointThreshold
                << ",\"focus_zero_based\":" << joint_focus << ",\"repeats\":" << joint_repeat
                << ",\"patterns\":" << joint_patterns << ",\"path_states\":" << joint_path_states
                << ",\"fallback\":" << (joint_fallback ? "true" : "false")
                << ",\"tuple_trials\":" << joint_tuples << ",\"prefix_qualified_tuples\":" << joint_prefix_passes
                << ",\"reading_tuple_cost\":" << joint_read_cost << ",\"rows\":";
        array_json(receipt, joint_rows);
        receipt << '}';
    }
