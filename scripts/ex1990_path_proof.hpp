// The numeric path queue keeps its usual masks. Each changed path expression
// also gets an immutable provenance node. Resolve individual deleted cells
// only when a later constraint needs them or the queue has a contradiction.
struct PathProof {
    struct Ref {
        Mask allowed = 0;
        uint32_t id = 0;
    };
    enum Kind { Values, Tag, Both, EitherBranch, Rotate, Image, Preimage, Guard, NotSingleton, Closed };
    struct Node {
        Ref left{}, right{};
        Kind kind = Tag;
        int argument = 0;
    };

    Solver& solver;
    Trace& trace;
    const Move& motion;
    const Mask full;
    const State before;
    std::vector<Node> nodes;
    std::vector<Trace::Values> value_tables;
    std::vector<Mask> tags;
    std::unordered_map<uint64_t, Mask> memo;
    std::array<Ref, Cards> resets{};
    std::array<Ref, Letters> names{};
    struct Branches { Ref ordinary, space, viable; };
    std::vector<Branches> paths;
    std::vector<Ref> after;
    std::vector<int> backward_stamp, forward_stamp;
    std::vector<std::array<Ref, 2>> disabled;
    std::array<Ref, Letters> backward_names{};
    std::vector<unsigned char> active;
    Ref sites, root_state{}, root_result{};
    int glyph = -1, pass = 0;
    int resolved = 0;
    bool root_ready = false;

    PathProof(Solver& solver, const State& state, const Move& motion)
        : solver(solver), trace(*solver.trace), motion(motion), full(solver.full), before(state),
          paths(state.action.size()), after(state.action.size()),
          backward_stamp(state.action.size()), forward_stamp(state.action.size()),
          disabled(state.action.size()) {
        nodes.reserve(state.action.size() * 12);
        tags.push_back(trace.input);
        nodes.push_back(Node{});
        for (int p = 0; p < solver.n; ++p)
            resets[p] = values(state.reset[p], trace.reset[p]);
        for (int p = 0; p < solver.a; ++p)
            names[p] = values(state.names[p], trace.names[p]);
        for (size_t v = 0; v < state.action.size(); ++v)
            for (int k = 0; k < 2; ++k)
                if (!(state.action[v] & (1 << k)))
                    disabled[v][k] = tag(0, trace.action_reasons[v][k]);
        sites = tag(state.possible_sites, trace.sites);
    }

    Ref add(Mask mask, Kind kind, Ref left, Ref right, int argument = 0) {
        if (nodes.size() >= 50000)
            return {mask, 1};
        nodes.push_back({left, right, kind, argument});
        return {mask, static_cast<uint32_t>(nodes.size())};
    }

    Ref values(Mask mask, const Trace::Values& reasons) {
        if (!Trace::collect(reasons, full & ~mask))
            return {mask};
        const int index = static_cast<int>(value_tables.size());
        value_tables.push_back(reasons);
        return add(mask, Values, {}, {}, index);
    }

    Ref tag(Mask mask, Mask reason) {
        if (!reason || mask == full)
            return {mask};
        const int index = static_cast<int>(tags.size());
        tags.push_back(reason);
        return add(mask, Tag, {}, {}, index);
    }

    Ref meet(Ref a, Ref b) {
        const Mask mask = a.allowed & b.allowed;
        if (a.allowed == full || (mask == b.allowed && !b.id))
            return b;
        if (b.allowed == full || (mask == a.allowed && !a.id))
            return a;
        return add(mask, Both, a, b);
    }

    Ref join(Ref a, Ref b) {
        const Mask mask = a.allowed | b.allowed;
        if (mask == full || (!a.id && !b.id))
            return {mask};
        if (!a.allowed && !a.id)
            return b;
        if (!b.allowed && !b.id)
            return a;
        return add(mask, EitherBranch, a, b);
    }

    Ref rotate(Ref ref, int offset) {
        if (!ref.id)
            return {solver.rotate(ref.allowed, offset)};
        return add(solver.rotate(ref.allowed, offset), Rotate, ref, {}, offset);
    }

    Ref ignore_singleton(Ref ref, bool singleton) {
        if (!singleton)
            return {full};
        assert(one(ref.allowed));
        if (!ref.id)
            return {full ^ ref.allowed};
        return add(full ^ ref.allowed, NotSingleton, ref, {});
    }

    Ref transport(Ref ref, bool backwards) {
        const Mask result = motion.apply(ref.allowed, backwards ? motion.backward : motion.forward, full);
        if (result == full || (!ref.allowed && !ref.id))
            return {result};
        return add(result, backwards ? Preimage : Image, ref, {});
    }

    // Restrict the space reader after both proving that the ordinary branch
    // was empty and deriving which space-reading sites remain possible.
    Ref guarded(Ref ref, Ref empty) {
        assert(!empty.allowed);
        if (!empty.id || ref.allowed == full)
            return ref;
        return add(ref.allowed, Guard, ref, empty);
    }

    Ref closed(Ref empty) {
        assert(!empty.allowed);
        return empty.id ? add(0, Closed, empty, {}) : empty;
    }

    Mask missing_all(Ref ref, Mask positions) {
        assert(!(ref.allowed & positions));
        Mask result = 0;
        while (positions && result != trace.input)
            result |= missing(ref, take(positions));
        return result;
    }

    static Mask smaller(Mask a, Mask b) { return count(a) <= count(b) ? a : b; }

    Mask via(const Node& node, int q) {
        const bool backwards = node.kind == Preimage;
        const Mask sources = backwards ? motion.forward[q] : motion.backward[q];
        Mask reason = 0;
        for (int p = 0; p < solver.n && reason != trace.input; ++p) {
            const bool unavailable = !(node.left.allowed & bit(p));
            const bool missing_arrow = !(sources & bit(p));
            assert(unavailable || missing_arrow);
            if (missing_arrow) {
                Mask arrow = backwards ? trace.arrows[q][p] : trace.arrows[p][q];
                if (p != q) {
                    if (!(before.possible_move & bit(q)))
                        arrow = smaller(trace.left[q], arrow);
                    if (!(before.possible_move & bit(p)))
                        arrow = smaller(arrow, trace.left[p]);
                }
                if (!(arrow & ~reason))
                    continue;
                if (!unavailable) {
                    reason |= arrow;
                    continue;
                }
                const Mask path = missing(node.left, p);
                reason |= smaller(arrow & ~reason, path & ~reason);
            } else {
                reason |= missing(node.left, p);
            }
        }
        return reason;
    }

    Mask missing(Ref ref, int p) {
        assert(!(ref.allowed & bit(p)));
        if (!ref.id)
            return 0;
        const uint64_t key = 128ULL * ref.id + p;
        if (const auto found = memo.find(key); found != memo.end())
            return found->second;
        const auto& node = nodes[ref.id - 1];
        if (++resolved > 5000)
            return trace.input;
        Mask result = 0;
        switch (node.kind) {
        case Values:
            return value_tables[node.argument][p];
        case Tag:
            return tags[node.argument];
        case Both:
            if (node.left.allowed & bit(p))
                result = missing(node.right, p);
            else {
                result = missing(node.left, p);
                if (result && !(node.right.allowed & bit(p)))
                    result = smaller(result, missing(node.right, p));
            }
            break;
        case EitherBranch:
            result = missing(node.left, p) | missing(node.right, p);
            break;
        case Rotate:
            result = missing(node.left, (p + solver.n - node.argument) % solver.n);
            break;
        case Image:
        case Preimage:
            result = via(node, p);
            break;
        case Guard:
            result = missing(node.left, p) | missing_all(node.right, full);
            break;
        case NotSingleton:
            result = missing_all(node.left, full & ~node.left.allowed);
            break;
        case Closed:
            result = missing_all(node.left, full);
            break;
        }
        memo.emplace(key, result);
        return result;
    }

    // Numeric masks can be reused when two glyphs have the same domain.
    // Their reasons cannot, since the cells refer to a different glyph.
    // Rebuild only the dependency cones consulted by this glyph's changes.
    void start_glyph(const State& state, int g) {
        glyph = g;
        ++pass;
        active = state.action;
        backward_names = names;
        root_state = resets[g];
        root_ready = false;
    }

    Ref children(int v) {
        Ref result{full};
        for (const int child : solver.events[v].children)
            result = meet(result, backward(child).viable);
        return result;
    }

    Branches backward(int v) {
        if (backward_stamp[v] == pass)
            return paths[v];
        const auto& event = solver.events[v];
        const auto separator = backward_names[solver.a - 1];
        const auto ordinary_site = ignore_singleton(separator, one(separator.allowed));
        const auto child = children(v);
        const bool reading = event.glyph == glyph;
        auto o = disabled[v][0], p = disabled[v][1];
        if (active[v] & Normal) {
            auto allowed = reading ? meet(sites, ordinary_site) : Ref{full};
            if (event.clue >= 0 && event.clue != solver.a - 1) {
                const auto name = backward_names[event.clue];
                allowed = meet(allowed, reading ? name : ignore_singleton(name, one(name.allowed)));
            }
            o = meet(rotate(child, 1), allowed);
        }
        if (active[v] & Space)
            p = meet(rotate(transport(child, true), 1), reading ? separator : ordinary_site);
        paths[v] = {o, p, join(o, p)};
        backward_stamp[v] = pass;
        return paths[v];
    }

    Ref root() {
        if (!root_ready) {
            root_result = root_state;
            for (const int v : solver.roots)
                root_result = meet(root_result, backward(v).viable);
            root_ready = true;
        }
        return root_result;
    }

    Branches forward(int v) {
        const int parent = solver.events[v].parent;
        const auto incoming = parent < 0 ? root() : outgoing(parent);
        const auto eligible = backward(v);
        const auto o = meet(incoming, eligible.ordinary);
        const auto p = meet(incoming, eligible.space);
        return {o, p, join(o, p)};
    }

    Ref outgoing(int v) {
        if (forward_stamp[v] != pass) {
            const auto reading = forward(v);
            after[v] = join(rotate(reading.ordinary, solver.n - 1),
                            transport(rotate(reading.space, solver.n - 1), false));
            forward_stamp[v] = pass;
        }
        return after[v];
    }

    bool fail(Ref empty) {
        trace.phase = 8;
        trace.conflict = missing_all(empty, full);
        return false;
    }

    void flush(const State& state) {
        for (int p = 0; p < solver.n; ++p) {
            assert(resets[p].allowed == state.reset[p]);
            for (Mask scan = before.reset[p] & ~state.reset[p]; scan;) {
                const int q = take(scan);
                trace.reset[p][q] = missing(resets[p], q);
            }
        }
        for (int x = 0; x < solver.a; ++x) {
            assert(names[x].allowed == state.names[x]);
            for (Mask scan = before.names[x] & ~state.names[x]; scan;) {
                const int p = take(scan);
                trace.names[x][p] = missing(names[x], p);
            }
        }
        for (size_t v = 0; v < state.action.size(); ++v)
            for (int k = 0; k < 2; ++k)
                if ((before.action[v] & ~state.action[v]) & (1 << k))
                    trace.action_reasons[v][k] = missing_all(disabled[v][k], full);
        for (int p = 0; p < solver.n; ++p)
            Trace::remove(trace.arrows[p], before.move_domains[p], state.move_domains[p], trace.input);
        if (before.bound_reads != state.bound_reads || before.required_sites != state.required_sites)
            trace.sites |= trace.input;
    }
};

std::optional<PathProof> path_proof;
