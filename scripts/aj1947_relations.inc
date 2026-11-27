    // The relation for a static trace is a layered graph of card positions.
    // Its edges are shared row arcs, not independent copies of a repeated row.
    // A path is accepted only when each row's entire arc pattern has a legal
    // completion in its current domain.
    using AjMove = uint64_t;
    using AjOptions = std::array<Mask, MaxCards>;
    static constexpr AjMove AjIdentity = 0xffffffff;
    struct AjPattern {
        Mask fixed = 0;
        AjMove active = AjIdentity;
        int size = 0;
    };

    struct AjDomain {
        std::vector<AjMove> values;
        AjOptions options{};
        uint64_t sets = 0;
        // Built on demand. Each nonidentity arc lists exactly its member moves.
        std::vector<std::vector<uint32_t>> postings;
    };

    struct AjState {
        std::vector<std::shared_ptr<AjDomain>> domains;
        std::vector<Mask> origins;
    };

    struct AjLayers {
        std::vector<Mask> positions;
        std::vector<Mask> destinations;
        bool possible;
    };

    struct AjRoute {
        std::vector<int> rows;
        std::vector<Mask> destinations;
        std::vector<int> repeated;
        AjLayers graph;
    };

    AjState aj_state;
    std::vector<Points> aj_reference;
    std::vector<int> aj_relations, aj_exact_order;
    std::vector<std::vector<int>> aj_by_row, aj_by_glyph;
    std::vector<uint64_t> aj_initial_sets, aj_root_sets, aj_root_moves;
    uint64_t aj_rounds = 0, aj_revisions = 0, aj_path_nodes = 0, aj_probes = 0;
    uint64_t aj_bindings = 0, aj_failures = 0, aj_checks = 0, aj_repeat_revisions = 0;
    uint64_t aj_joint_pairs = 0, aj_joint_tests = 0, aj_pair_left = 0, aj_pair_right = 0;
    bool aj_root_ok = false, aj_pair_complete = false;
    double aj_root_cpu = 0;

    static int aj_dest(AjMove move, int k) { return (move >> (8*k)) & 255; }
    static int aj_src(AjMove move, int k) { return (move >> (32 + 8*k)) & 255; }
    static uint32_t aj_set(AjMove move) { return uint32_t(move); }

    static uint64_t aj_order(uint32_t set) {
        int size = 0;
        for (uint32_t left = set; (left & 255) != 255; left >>= 8) {
            if (++size == 4) break;
        }
        return (uint64_t(size) << 32) | __builtin_bswap32(set);
    }

    using AjIterator = std::vector<AjMove>::const_iterator;

    static std::pair<AjIterator, AjIterator> aj_equal_range(const std::vector<AjMove>& values, uint32_t set) {
        const auto order = aj_order(set);
        const auto first = std::lower_bound(values.begin(), values.end(), order,
            [](AjMove value, uint64_t rank) { return aj_order(aj_set(value)) < rank; });
        const auto last = std::upper_bound(first, values.end(), order,
            [](uint64_t rank, AjMove value) { return rank < aj_order(aj_set(value)); });
        return std::pair(first, last);
    }

    static AjMove aj_add(AjMove move, int k, int p, int q) {
        return (move & ~(AjMove(255) << (8*k))) | (AjMove(p) << (8*k)) | (AjMove(q) << (32 + 8*k));
    }

    static AjMove aj_encode(Mask points, const Move& move) {
        AjMove result = AjIdentity;
        for (int k = 0; points; ++k, points &= points - 1)
            result = aj_add(result, k, first(points), move.source[k]);
        return result;
    }

    static AjMove aj_encode(const Points& pull, int size) {
        AjMove result = AjIdentity;
        for (int p = 0, k = 0; p < size; ++p)
            if (pull[p] != p) result = aj_add(result, k++, p, pull[p]);
        return result;
    }

    static Mask aj_support(AjMove value) {
        Mask result = 0;
        for (int k = 0; k < 4 && aj_dest(value, k) != 255; ++k) result |= bit(aj_dest(value, k));
        return result;
    }

    static uint32_t aj_set_code(Mask support) {
        return aj_set(aj_encode(support, Move{}));
    }

    static int aj_pull(AjMove value, int p) {
        for (int k = 0; k < 4 && aj_dest(value, k) <= p; ++k)
            if (aj_dest(value, k) == p) return aj_src(value, k);
        return p;
    }

    static AjMove aj_projection(AjMove value, Mask cells) {
        AjMove result = AjIdentity;
        for (int k = 0, j = 0; k < 4 && aj_dest(value, k) != 255; ++k) {
            const int p = aj_dest(value, k);
            if (cells & bit(p)) result = aj_add(result, j++, p, aj_src(value, k));
        }
        return result;
    }

    static bool aj_matches(AjMove value, const AjPattern& pattern) {
        for (int k = 0; k < pattern.size; ++k)
            if (aj_pull(value, aj_dest(pattern.active, k)) != aj_src(pattern.active, k)) return false;
        if (!pattern.fixed) return true;
        for (int k = 0; k < 4 && aj_dest(value, k) != 255; ++k)
            if (pattern.fixed & bit(aj_dest(value, k))) return false;
        return true;
    }

    std::shared_ptr<AjDomain> aj_make_domain(std::vector<AjMove> values) const {
        auto domain = std::make_shared<AjDomain>();
        domain->values = std::move(values);
        Mask always_moves = all;
        uint32_t previous = 0;
        for (AjMove move : domain->values) {
            if (previous != aj_set(move)) {
                previous = aj_set(move);
                ++domain->sets;
                always_moves &= aj_support(move);
            }
            for (int k = 0; k < 4 && aj_dest(move, k) != 255; ++k)
                domain->options[aj_dest(move, k)] |= bit(aj_src(move, k));
        }
        for (Mask fixed = all ^ always_moves; fixed; fixed &= fixed - 1)
            domain->options[first(fixed)] |= bit(first(fixed));
        return domain;
    }

    void aj_index(AjDomain& domain) {
        // Omitting the index uses a full scan of the same finite domain.
        if (!domain.postings.empty() || domain.values.size() < 40 || domain.values.size() > 750'000) return;
        domain.postings.resize(n*n);
        for (uint32_t i = 0; i < domain.values.size(); ++i) {
            const AjMove value = domain.values[i];
            for (int k = 0; k < 4 && aj_dest(value, k) != 255; ++k)
                domain.postings[n * aj_dest(value, k) + aj_src(value, k)].push_back(i);
        }
    }

    Mask aj_unadvance(Mask positions) const { return (positions >> 1) | ((positions & 1) << (n - 1)); }
    Mask aj_advance(Mask sources) const { return ((sources << 1) & all) | (sources >> (n - 1)); }

    Mask aj_origins(const Route& route, const AjState& state) const {
        return route.start >= 0 ? bit(route.start) : state.origins[route.reset_glyph];
    }

    // Recompute the old corridor with the current arc and reset projections.
    // These projections are safe for repeated rows. Exact revision below keeps
    // the accumulated row restrictions all the way along the same path.
    AjLayers aj_layers(int index, const std::vector<AjOptions>& options, const AjState& state) const {
        const auto& route = routes[index];
        const int length = int(route.actions.size());
        AjLayers result{std::vector<Mask>(length + 1), std::vector<Mask>(length), false};
        auto& positions = result.positions;
        positions[0] = aj_origins(route, state);
        for (int i = 0; i < length && positions[i]; ++i) {
            const Mask sources = aj_unadvance(positions[i]);
            const auto& arcs = options[route.actions[i]];
            for (Mask exits = route.reachable[i+1]; exits; exits &= exits - 1)
                if (arcs[first(exits)] & sources) positions[i+1] |= bit(first(exits));
        }
        if (!(positions[length] & bit(route.target))) return result;
        positions[length] = bit(route.target);
        for (int i = length - 1; i >= 0; --i) {
            const Mask sources = aj_unadvance(positions[i]);
            const auto& arcs = options[route.actions[i]];
            Mask viable = 0;
            for (Mask exits = positions[i+1]; exits; exits &= exits - 1)
                viable |= arcs[first(exits)] & sources;
            positions[i] = aj_advance(viable);
            result.destinations[i] = positions[i+1];
        }
        result.possible = true;
        return result;
    }

    bool aj_reset(AjState& state) {
        Mask assigned = 0;
        for (int glyph = 0; glyph < n; ++glyph) {
            if (read_root[glyph] >= 0) state.origins[glyph] &= bit(read_root[glyph]);
            if (!state.origins[glyph]) return false;
            if (count(state.origins[glyph]) == 1) {
                if (assigned & state.origins[glyph]) return false;
                assigned |= state.origins[glyph];
            }
        }
        for (int glyph = 0; glyph < n; ++glyph)
            if (count(state.origins[glyph]) > 1) state.origins[glyph] &= ~assigned;
        return std::all_of(state.origins.begin(), state.origins.end(), [](Mask value) { return value != 0; });
    }

    bool aj_relax(AjState& state, std::vector<AjOptions>& options) {
        bool changed;
        do {
            ++aj_rounds;
            changed = false;
            const auto origins = state.origins;
            if (!aj_reset(state)) return false;
            for (int index : aj_relations) {
                if (stop()) return false;
                const auto& route = routes[index];
                const auto layer = aj_layers(index, options, state);
                if (!layer.possible) return false;
                if (route.start < 0) state.origins[route.reset_glyph] &= layer.positions[0];
                for (int i = 0; i < int(route.actions.size()); ++i) {
                    auto& arcs = options[route.actions[i]];
                    const Mask sources = aj_unadvance(layer.positions[i]);
                    const Mask exits = layer.destinations[i];
                    if (count(exits) == 1) {
                        const int p = first(exits);
                        changed |= bool(arcs[p] & ~sources);
                        arcs[p] &= sources;
                    }
                    if (count(sources) == 1) {
                        for (Mask out = all ^ exits; out; out &= out - 1) {
                            const int p = first(out);
                            changed |= bool(arcs[p] & sources);
                            arcs[p] &= ~sources;
                        }
                    }
                }
            }
            changed |= origins != state.origins;
        } while (changed);
        return true;
    }

    struct AjRequirements {
        Mask required = 0, eligible = 0;
        std::vector<Mask> touches;
        bool possible = true;
    };

    std::vector<AjRequirements> aj_requirements(const std::vector<AjOptions>& options) const {
        std::vector<AjRequirements> limits(a);
        for (int x = 0; x < a; ++x) {
            for (int p = 0; p < n; ++p) {
                if (!options[x][p]) limits[x].possible = false;
                if (!(options[x][p] & bit(p))) limits[x].required |= bit(p);
                if (options[x][p] & ~bit(p)) limits[x].eligible |= bit(p);
            }
        }
        for (const auto& touch : touches) {
            int owner = -1;
            Mask candidates = 0;
            for (int cell : touch) {
                const int x = cell / n;
                const Mask p = bit(cell % n);
                if (!(limits[x].eligible & p)) continue;
                if (owner >= 0 && owner != x) {
                    owner = -2;
                    break;
                }
                owner = x;
                candidates |= p;
            }
            if (owner == -1) limits[0].possible = false;
            if (owner < 0) continue;
            if (count(candidates) == 1) limits[owner].required |= candidates;
            else limits[owner].touches.push_back(candidates);
        }
        for (auto& need : limits)
            need.possible &= !(need.required & ~need.eligible) && count(need.required) <= 4;
        return limits;
    }

    static bool aj_legal(AjMove value, const AjOptions& options, const AjRequirements& need) {
        const Mask support = aj_support(value);
        if ((need.required & ~support) || (support & ~need.eligible)) return false;
        for (Mask touch : need.touches) if (!(touch & support)) return false;
        for (int k = 0; k < 4 && aj_dest(value, k) != 255; ++k)
            if (!(options[aj_dest(value, k)] & bit(aj_src(value, k)))) return false;
        return true;
    }

    bool aj_domains(AjState& state, const std::vector<AjOptions>& options) {
        const auto limits = aj_requirements(options);
        for (int x = 0; x < a; ++x) {
            if (!limits[x].possible) return false;
            auto& current = state.domains[x];
            std::vector<AjMove> values;
            const Row& row = rows[x];
            const auto& need = limits[x];
            if (current) {
                if (need.touches.empty() && current->options == options[x]) continue;
                for (AjMove value : current->values) {
                    if (stop()) return false;
                    if (aj_legal(value, options[x], need)) values.push_back(value);
                }
                if (values.size() == current->values.size()) continue;
            } else if (row.policy == 1) {
                const AjMove value = aj_encode(row.pull, n);
                if (aj_legal(value, options[x], need)) values.push_back(value);
            } else {
                auto visit = [&](Mask support) {
                    if (stop()) return false;
                    if ((need.required & ~support) || (support & ~need.eligible)) return true;
                    for (Mask touch : need.touches) if (!(touch & support)) return true;
                    row.each_move(support, options[x], [&](const Move& move) {
                        values.push_back(aj_encode(support, move));
                        return true;
                    });
                    return true;
                };
                if (row.policy == 0) visit(row.selected);
                else if (!row.pool.empty()) {
                    for (Mask support : row.pool) if (!visit(support)) break;
                } else {
                    each_support(need.required, need.eligible, visit);
                }
                if (capped) return false;
                if (!row.pool.empty())
                    std::stable_sort(values.begin(), values.end(), [](AjMove p, AjMove q) {
                        return aj_order(aj_set(p)) < aj_order(aj_set(q));
                    });
            }
            current = aj_make_domain(std::move(values));
            if (current->values.empty()) return false;
        }
        return true;
    }

    bool aj_has_pattern(AjDomain& domain, const AjPattern& pattern, uint32_t& hint) {
        if (hint < domain.values.size() && aj_matches(domain.values[hint], pattern)) return true;
        aj_index(domain);
        const std::vector<uint32_t>* rare = nullptr;
        if (!domain.postings.empty()) {
            for (int k = 0; k < pattern.size; ++k) {
                const auto& posting = domain.postings[n * aj_dest(pattern.active, k) + aj_src(pattern.active, k)];
                if (!rare || posting.size() < rare->size()) rare = &posting;
            }
        }
        if (rare) {
            for (uint32_t i : *rare) {
                if (stop()) return false;
                if (aj_matches(domain.values[i], pattern)) {
                    hint = i;
                    return true;
                }
            }
        } else {
            for (uint32_t i = 0; i < domain.values.size(); ++i) {
                if (stop()) return false;
                if (aj_matches(domain.values[i], pattern)) {
                    hint = i;
                    return true;
                }
            }
        }
        return false;
    }

    AjRoute aj_route(int index, const std::vector<AjOptions>& options, const AjState& state) const {
        const auto layer = aj_layers(index, options, state);
        AjRoute result{{}, std::vector<Mask>(a), std::vector<int>(a), layer};
        const auto& route = routes[index];
        for (int i = 0; i < int(route.actions.size()); ++i) {
            const int x = route.actions[i];
            Mask variable = 0;
            for (Mask left = layer.destinations[i]; left; left &= left - 1)
                if (count(options[x][first(left)]) > 1) variable |= bit(first(left));
            if (variable) {
                if (!result.repeated[x]++) result.rows.push_back(x);
                result.destinations[x] |= variable;
            }
        }
        return result;
    }

    struct AjPath {
        std::vector<AjPattern> patterns;
        std::vector<uint32_t> hints;
        std::vector<AjMove> pins;
        std::vector<bool> pinned;
        std::vector<Mask> pin_cells;
        int end = -1;

        explicit AjPath(int alphabet)
            : patterns(alphabet), hints(alphabet, 0), pins(alphabet), pinned(alphabet, false), pin_cells(alphabet) {}
    };

    // Search the exact layered relation without enumerating products of row
    // sets. Reaching a layer with two mutually inconsistent arcs for a row
    // cannot proceed, even when both arcs exist individually in its domain.
    bool aj_path(const Route& route, const AjRoute& relation, AjState& state,
                 const std::vector<AjOptions>& options, AjPath& path, int layer, int dest) {
        ++aj_path_nodes;
        if (stop()) return false;
        if (layer < 0) {
            path.end = dest;
            return true;
        }
        const int x = route.actions[layer];
        const Mask arcs = options[x][dest] & aj_unadvance(relation.graph.positions[layer]);
        if (count(options[x][dest]) == 1)
            return arcs && aj_path(route, relation, state, options, path, layer - 1, forward(first(arcs)));
        if (path.pinned[x]) {
            const int source = aj_pull(path.pins[x], dest);
            if (!(arcs & bit(source)) ||
                !aj_path(route, relation, state, options, path, layer - 1, forward(source))) return false;
            path.pin_cells[x] |= bit(dest);
            return true;
        }
        auto& pattern = path.patterns[x];
        if (pattern.fixed & bit(dest))
            return (arcs & bit(dest)) && aj_path(route, relation, state, options, path, layer - 1, forward(dest));
        for (int k = 0; k < pattern.size; ++k) {
            if (aj_dest(pattern.active, k) != dest) continue;
            const int source = aj_src(pattern.active, k);
            return (arcs & bit(source)) &&
                aj_path(route, relation, state, options, path, layer - 1, forward(source));
        }
        const AjPattern save = pattern;
        const auto try_arc = [&](int source) {
            if (source == dest) pattern.fixed |= bit(dest);
            else {
                if (pattern.size == 4) return false;
                pattern.active = aj_add(pattern.active, pattern.size++, dest, source);
            }
            if (aj_has_pattern(*state.domains[x], pattern, path.hints[x]) &&
                aj_path(route, relation, state, options, path, layer - 1, forward(source))) return true;
            pattern = save;
            return false;
        };
        if ((arcs & bit(dest)) && try_arc(dest)) return true;
        for (Mask remaining = arcs & ~bit(dest); remaining && !capped; remaining &= remaining - 1)
            if (try_arc(first(remaining))) return true;
        return false;
    }

    // If each uncertain row appears only once, the corridor is already exact.
    // General repeated-row traces instead query the exact relation. A set of
    // values with the same projected arcs shares one support query.
    bool aj_revise(int index, AjState& state, const std::vector<AjOptions>& options) {
        ++aj_revisions;
        const auto& route = routes[index];
        auto relation = aj_route(index, options, state);
        if (!relation.graph.possible) return false;
        if (relation.rows.empty()) {
            if (route.start < 0) state.origins[route.reset_glyph] &= relation.graph.positions[0];
            return true;
        }
        const bool general = std::any_of(relation.rows.begin(), relation.rows.end(),
                                         [&](int x) { return relation.repeated[x] > 1; });
        if (!general) {
            for (int i = 0; i < int(route.actions.size()); ++i) {
                const int x = route.actions[i];
                const Mask destinations = relation.destinations[x] & relation.graph.destinations[i];
                if (!destinations) continue;
                const Mask sources = aj_unadvance(relation.graph.positions[i]);
                // Any viable destination whose arc is constant already supplies
                // a support to every member of this row's domain.
                if (relation.graph.destinations[i] & ~destinations) continue;
                auto& domain = state.domains[x];
                std::vector<AjMove> keep;
                for (AjMove value : domain->values) {
                    if (stop()) return false;
                    for (Mask exits = destinations; exits; exits &= exits - 1) {
                        if (sources & bit(aj_pull(value, first(exits)))) {
                            keep.push_back(value);
                            break;
                        }
                    }
                }
                if (keep.empty()) return false;
                if (keep.size() != domain->values.size()) domain = aj_make_domain(std::move(keep));
            }
            if (route.start < 0) state.origins[route.reset_glyph] &= relation.graph.positions[0];
            return true;
        }
        ++aj_repeat_revisions;
        // Read all supports against the same domain snapshot, then intersect
        // them together. The outer worklist repeats this to a fixed point.
        auto next = state.domains;
        std::vector<std::vector<AjPattern>> witnesses(a);
        for (int x : relation.rows) {
            std::unordered_map<AjMove, bool> tested;
            std::vector<AjMove> keep;
            auto& domain = state.domains[x];
            for (AjMove value : domain->values) {
                if (stop()) return false;
                const AjMove signature = aj_projection(value, relation.destinations[x]);
                const auto known = tested.find(signature);
                if (known != tested.end()) {
                    if (known->second) keep.push_back(value);
                    continue;
                }
                auto& cache = witnesses[x];
                const auto found = std::find_if(cache.rbegin(), cache.rend(),
                                                [&](const AjPattern& pattern) { return aj_matches(value, pattern); });
                if (found != cache.rend()) {
                    keep.push_back(value);
                    continue;
                }
                AjPath path(a);
                path.pinned[x] = true;
                path.pins[x] = value;
                ++aj_probes;
                const bool viable = aj_path(route, relation, state, options, path,
                                            int(route.actions.size()) - 1, route.target);
                if (capped) return false;
                tested.emplace(signature, viable);
                if (!viable) continue;
                if (!path.pin_cells[x]) {
                    keep = domain->values;
                    break;
                }
                keep.push_back(value);
                if (cache.size() < 32) {
                    AjPattern pattern;
                    pattern.active = aj_projection(value, path.pin_cells[x]);
                    const Mask active = aj_support(pattern.active);
                    pattern.size = count(active);
                    pattern.fixed = path.pin_cells[x] ^ active;
                    cache.push_back(pattern);
                }
                for (int other : relation.rows)
                    if (other != x && witnesses[other].size() < 32) witnesses[other].push_back(path.patterns[other]);
            }
            if (keep.empty()) return false;
            if (keep.size() != domain->values.size()) next[x] = aj_make_domain(std::move(keep));
        }
        if (route.start < 0) {
            Mask viable = 0;
            for (Mask starts = relation.graph.positions[0]; starts; starts &= starts - 1) {
                const int p = first(starts);
                AjPath path(a);
                AjRoute anchored = relation;
                anchored.graph.positions[0] = bit(p);
                ++aj_probes;
                if (aj_path(route, anchored, state, options, path,
                            int(route.actions.size()) - 1, route.target)) viable |= bit(p);
                if (capped) return false;
            }
            state.origins[route.reset_glyph] &= viable;
            if (!state.origins[route.reset_glyph]) return false;
        }
        state.domains = std::move(next);
        return true;
    }

    void aj_audit(const AjState& state) {
        if (aj_reference.empty()) return;
        for (int x = 0; x < a; ++x) {
            const auto& values = state.domains[x]->values;
            const AjMove expected = aj_encode(aj_reference[x], n);
            assert(std::find(values.begin(), values.end(), expected) != values.end());
            ++aj_checks;
        }
    }

    std::vector<AjOptions> aj_options(const AjState& state) const {
        std::vector<AjOptions> result;
        for (int x = 0; x < a; ++x)
            result.push_back(state.domains[x] ? state.domains[x]->options : rows[x].allowed);
        return result;
    }

    bool aj_propagate(AjState& state, bool root) {
        auto options = aj_options(state);
        if (!aj_relax(state, options) || !aj_domains(state, options)) return false;
        if (root) {
            aj_initial_sets.clear();
            for (const auto& domain : state.domains) aj_initial_sets.push_back(domain->sets);
            aj_audit(state);
        }
        std::vector<bool> dirty(routes.size(), true);
        bool changed;
        do {
            changed = false;
            const auto sweep = state;
            options = aj_options(state);
            if (!aj_relax(state, options) || !aj_domains(state, options)) return false;
            options = aj_options(state);
            for (int index : aj_exact_order) {
                if (stop()) return false;
                if (!dirty[index]) continue;
                dirty[index] = false;
                const auto previous = state;
                if (!aj_revise(index, state, options)) return false;
                for (int x : aj_relations_rows[index]) {
                    if (previous.domains[x] == state.domains[x]) continue;
                    options[x] = state.domains[x]->options;
                    for (int other : aj_by_row[x]) if (other != index) dirty[other] = true;
                }
                const int glyph = routes[index].reset_glyph;
                if (glyph >= 0 && previous.origins[glyph] != state.origins[glyph])
                    for (int other : aj_by_glyph[glyph]) if (other != index) dirty[other] = true;
            }
            for (int x = 0; x < a; ++x) {
                if (state.domains[x] == sweep.domains[x]) continue;
                changed = true;
                for (int index : aj_by_row[x]) dirty[index] = true;
            }
            for (int glyph = 0; glyph < n; ++glyph) {
                if (state.origins[glyph] == sweep.origins[glyph]) continue;
                changed = true;
                for (int index : aj_by_glyph[glyph]) dirty[index] = true;
            }
            if (root) aj_audit(state);
        } while (changed);
        return true;
    }

    std::vector<std::vector<int>> aj_relations_rows;

    void aj_prepare() {
        aj_by_row.resize(a);
        aj_by_glyph.resize(n);
        aj_relations_rows.resize(routes.size());
        aj_state.domains.resize(a);
        aj_state.origins.resize(n);
        for (int glyph = 0; glyph < n; ++glyph)
            aj_state.origins[glyph] = read_root[glyph] >= 0 ? bit(read_root[glyph]) : opened_origins;
        for (int index = 0; index < int(routes.size()); ++index) {
            const auto& route = routes[index];
            auto& scope = aj_relations_rows[index];
            for (int x : route.actions) {
                if (rows[x].policy == 1 || std::find(scope.begin(), scope.end(), x) != scope.end()) continue;
                scope.push_back(x);
                aj_by_row[x].push_back(index);
            }
            if (route.reset_glyph >= 0) aj_by_glyph[route.reset_glyph].push_back(index);
            aj_relations.push_back(index);
        }
        aj_exact_order = aj_relations;
        std::stable_sort(aj_exact_order.begin(), aj_exact_order.end(), [&](int p, int q) {
            const auto rank = [&](int i) {
                const auto& r = routes[i];
                return std::tuple(r.start < 0, aj_relations_rows[i].size(), r.width_score, r.actions.size(), i);
            };
            return rank(p) < rank(q);
        });
        aj_root_ok = aj_propagate(aj_state, true);
        aj_root_cpu = elapsed_cpu();
        for (const auto& domain : aj_state.domains) {
            aj_root_sets.push_back(domain ? domain->sets : 0);
            aj_root_moves.push_back(domain ? domain->values.size() : 0);
        }
        if (!aj_root_ok && !capped && !aj_reference.empty()) assert(false && "Planted root was rejected");
    }

    Reasons aj_context(int levels) const {
        Reasons result;
        for (int level = 1; level <= levels; ++level) result.set(level);
        return result;
    }

    template<class Resume>
    Result aj_bind(int x, uint32_t set, const AjMove* move, Resume resume) {
        if (!aj_mode) return resume();
        const auto& domain = aj_state.domains[x];
        if (domain->values.size() == 1) return resume();
        ++aj_bindings;
        std::vector<AjMove> values;
        const auto [start, end] = aj_equal_range(domain->values, set);
        if (move) {
            if (std::find(start, end, *move) != end) values.push_back(*move);
        } else {
            values.assign(start, end);
        }
        if (values.size() == domain->values.size()) return resume();
        if (values.empty()) return {false, aj_context(depth)};
        AjState saved = aj_state;
        aj_state.domains[x] = aj_make_domain(std::move(values));
        Result result;
        if (aj_propagate(aj_state, false)) result = resume();
        else if (!capped) {
            ++aj_failures;
            result.conflict = aj_context(depth);
        }
        aj_state = std::move(saved);
        return result;
    }

    struct AjClass {
        std::vector<AjMove> projections;
        uint64_t sets = 0;
    };

    static std::vector<AjClass> aj_classes(const AjDomain& domain, Mask cells) {
        std::map<std::vector<AjMove>, uint64_t> groups;
        std::vector<AjMove> projections;
        uint32_t previous = 0;
        const auto finish = [&] {
            if (projections.empty()) return;
            std::sort(projections.begin(), projections.end());
            projections.erase(std::unique(projections.begin(), projections.end()), projections.end());
            ++groups[projections];
            projections.clear();
        };
        for (AjMove value : domain.values) {
            if (aj_set(value) != previous) finish();
            previous = aj_set(value);
            projections.push_back(aj_projection(value, cells));
        }
        finish();
        std::vector<AjClass> result;
        for (const auto& [arcs, sets] : groups) result.push_back({arcs, sets});
        return result;
    }

    // Count distinct moved-set pairs through FA's constraint 344 in the
    // propagated domains. Any other row is existential within its domain.
    void aj_count_pair() {
        if (routes.size() != 461 || a != 28) return;
        constexpr int left = 6, right = 17, index = 343;
        const auto options = aj_options(aj_state);
        const auto relation = aj_route(index, options, aj_state);
        assert(relation.graph.possible);
        const auto& route = routes[index];
        const auto first = aj_classes(*aj_state.domains[left], relation.destinations[left]);
        const auto second = aj_classes(*aj_state.domains[right], relation.destinations[right]);
        std::map<std::pair<AjMove, AjMove>, bool> supported;
        std::vector<bool> reached_second(second.size());
        for (auto& p : first) {
            bool reached_first = false;
            for (size_t j = 0; j < second.size(); ++j) {
                if (stop()) return;
                const auto& q = second[j];
                bool viable = false;
                for (AjMove one : p.projections) {
                    for (AjMove two : q.projections) {
                        const auto key = std::pair{one, two};
                        const auto known = supported.find(key);
                        if (known != supported.end()) viable = known->second;
                        else {
                            // Projection elides singleton cells; use their
                            // ordinary transitions in the relation.
                            AjPath path(a);
                            path.pinned[left] = path.pinned[right] = true;
                            path.pins[left] = one;
                            path.pins[right] = two;
                            ++aj_joint_tests;
                            viable = aj_path(route, relation, aj_state, options, path,
                                             int(route.actions.size()) - 1, route.target);
                            if (capped) return;
                            supported.emplace(key, viable);
                        }
                        if (viable) break;
                    }
                    if (viable) break;
                }
                if (!viable) continue;
                aj_joint_pairs += p.sets * q.sets;
                reached_first = reached_second[j] = true;
            }
            if (reached_first) aj_pair_left += p.sets;
        }
        for (size_t j = 0; j < second.size(); ++j)
            if (reached_second[j]) aj_pair_right += second[j].sets;
        aj_pair_complete = true;
    }

    void aj_write(std::ostream& out) {
        out << ",\"arcjoint\":{\"mode\":" << aj_mode << ",\"relations\":" << aj_relations.size()
            << ",\"root_fixed_point\":" << (aj_root_ok ? "true" : "false")
            << ",\"root_cpu_seconds\":" << aj_root_cpu << ",\"relaxation_sweeps\":" << aj_rounds
            << ",\"relation_revisions\":" << aj_revisions << ",\"repeated_revisions\":" << aj_repeat_revisions
            << ",\"probes\":" << aj_probes << ",\"path_nodes\":" << aj_path_nodes
            << ",\"bindings\":" << aj_bindings << ",\"binding_conflicts\":" << aj_failures
            << ",\"planted_row_checks\":" << aj_checks
            << ",\"pair_complete\":" << (aj_pair_complete ? "true" : "false")
            << ",\"pair_count\":" << aj_joint_pairs << ",\"pair_tests\":" << aj_joint_tests
            << ",\"pair_row6\":" << aj_pair_left << ",\"pair_row17\":" << aj_pair_right
            << ",\"initial_moved_sets\":";
        array_json(out, aj_initial_sets);
        out << ",\"root_moved_sets\":";
        array_json(out, aj_root_sets);
        out << ",\"root_full_moves\":";
        array_json(out, aj_root_moves);
        out << '}';
    }
