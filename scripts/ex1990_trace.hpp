// Included in the fast Separator16 solver. A reason bit names one input
// card; its sign is fixed by that query's original membership assignment.
struct Trace {
    using Values = std::array<Mask, Cards>;
    std::array<Values, Letters> names{};
    std::array<Values, Cards> arrows{}, reset{};
    Values entered{}, left{}, forced{};
    std::vector<std::array<Mask, 2>> action_reasons;
    Mask input{};
    Mask sites{}, demands{}, conflict{};
    int phase = 0;

    static Mask collect(const Values& reasons, Mask values) {
        Mask result = 0;
        while (values)
            result |= reasons[take(values)];
        return result;
    }

    static void remove(Values& reasons, Mask previous, Mask current, Mask cause) {
        for (Mask deleted = previous & ~current; deleted;)
            reasons[take(deleted)] = cause;
    }

    static Mask missing_rows(const auto& reasons, const auto& domains, Mask full, int rows) {
        Mask cause = 0;
        for (int p = 0; p < rows; ++p)
            cause |= collect(reasons[p], full & ~domains[p]);
        return cause;
    }

    Mask phase_inputs(const State& state, Mask full, int n, int a, int phase) const {
        const auto name_inputs = [&] {
            return sites | missing_rows(names, state.names, full, a);
        };
        if (phase == 3)
            return name_inputs();
        if (phase == 4)
            return name_inputs() | missing_rows(reset, state.reset, full, n);
        if (phase == 6) {
            Mask cause = 0;
            for (const auto& row : action_reasons)
                cause |= row[0] | row[1];
            return cause;
        }
        if (phase == 7)
            return missing_rows(reset, state.reset, full, n);
        return input;
    }

    void annotate(const State& old, const State& next, Mask cause) {
        for (int p = 0; p < Cards; ++p) {
            remove(reset[p], old.reset[p], next.reset[p], cause);
            remove(arrows[p], old.move_domains[p], next.move_domains[p], cause);
            if (p < Letters)
                remove(names[p], old.names[p], next.names[p], cause);
        }
        remove(entered, next.required_move, old.required_move, cause);
        remove(left, old.possible_move, next.possible_move, cause);
        if (old.possible_sites != next.possible_sites ||
            old.required_sites != next.required_sites || old.bound_reads != next.bound_reads)
            sites |= cause;
        for (size_t v = 0; v < old.action.size(); ++v)
            for (int k = 0; k < 2; ++k)
                if ((old.action[v] & ~next.action[v]) & (1 << k))
                    action_reasons[v][k] = cause;
    }
};

std::unique_ptr<Trace> trace;

template <typename Operation>
bool trace_phase(State& state, int phase, Operation operation) {
    if (!trace)
        return operation();
    const State before = state;
    const Mask cause = trace->phase_inputs(state, full, n, a, phase);
    const size_t previous_demands = support_demands.size();
    const bool consistent = operation();
    if (consistent) {
        trace->annotate(before, state, cause);
        if (support_demands.size() != previous_demands)
            trace->demands |= cause;
    } else {
        trace->phase = phase;
        trace->conflict = cause;
    }
    return consistent;
}

struct RejectedBridge {
    const BridgeCandidate* candidate;
    Mask reason;
};

struct BridgeProof {
    Solver& solver;
    Trace& trace;
    const int space;
    const Mask gauge;
    std::vector<Trace::Values> readers;
    std::vector<RejectedBridge> rejected;
    Mask earlier = 0;

    int absolute(int p) const { return (p + space) % solver.n; }

    BridgeProof(Solver& solver, int space)
        : solver(solver), trace(*solver.trace), space(space),
          gauge(Trace::collect(trace.names[solver.a - 1], solver.full & ~bit(space))),
          readers(solver.relative_domains.size()) {}

    // Keep enough input facts to witness the cardinality violation, preferring
    // facts whose reasons are already present in the proof.
    template <typename Reason>
    static Mask enough(Mask values, int needed, Mask seed, Reason reason) {
        Mask proof = seed;
        while (needed-- > 0) {
            assert(values);
            Mask best = 0;
            int chosen = -1;
            for (Mask scan = values; scan;) {
                const int p = take(scan);
                const Mask why = reason(p);
                if (chosen < 0 || count(why & ~proof) < count(best & ~proof)) {
                    best = why;
                    chosen = p;
                    if (!(best & ~proof))
                        break;
                }
            }
            values &= ~bit(chosen);
            proof |= best;
        }
        return proof;
    }

    template <typename Coordinate>
    static std::optional<Mask> membership(const Solver& solver, Mask must, Mask may,
                                          Mask required, Mask excluded, Mask seed,
                                          Coordinate coordinate) {
        auto& trace = *solver.trace;
        std::optional<Mask> best;
        auto consider = [&](Mask reason) {
            if (!best || count(reason & ~seed) < count(*best & ~seed))
                best = reason;
        };
        if ((required & excluded) != 0)
            consider(0);
        for (Mask scan = (must & ~may) | (must & excluded) | (required & ~may); scan;) {
            const int p = take(scan), card = coordinate(p);
            consider(((must & bit(p)) && !(required & bit(p)) ? trace.entered[card] : 0) |
                     (!(may & bit(p)) && !(excluded & bit(p)) ? trace.left[card] : 0));
        }
        const int extra = solver.width + 1 - count(required);
        if ((!best || count(*best & ~seed) > 1) && count(must & ~required) >= extra)
            consider(enough(must & ~required, extra, seed,
                            [&](int p) { return trace.entered[coordinate(p)]; }) & ~seed);
        const int deficit = solver.n - solver.width + 1 - count(excluded);
        const Mask unavailable = solver.full & ~(may | excluded);
        if ((!best || count(*best & ~seed) > 1) && count(unavailable) >= deficit)
            consider(enough(unavailable, deficit, seed,
                            [&](int p) { return trace.left[coordinate(p)]; }) & ~seed);
        return best;
    }

    void eliminate(const Bridge& bridge, const BridgeCandidate& candidate, Mask left,
                   Mask right, Mask required, Mask possible, const Domains& move) {
        std::optional<Mask> reason;
        auto consider = [&](Mask why) {
            if (!reason || count(why & ~earlier) < count(*reason & ~earlier))
                reason = why;
        };
        if (!(left & bit(candidate.left)))
            consider(readers[bridge.left][candidate.left]);
        if (!(right & bit(candidate.right)))
            consider(readers[bridge.right][candidate.right]);
        for (const auto& [p, q] : candidate.arrows)
            if (!(move[p] & bit(q)))
                consider(trace.arrows[absolute(p)][absolute(q)]);
        if (!reason || (*reason & ~earlier))
            if (auto why = membership(solver, required, possible, candidate.required,
                                      candidate.excluded, 0,
                                      [&](int p) { return absolute(p); }))
                consider(*why);
        assert(reason);
        earlier |= *reason;
        rejected.push_back({&candidate, *reason});
    }

    template <typename Test>
    Mask because(Test alternative) const {
        Mask result = gauge;
        for (const auto& rejection : rejected)
            if (alternative(*rejection.candidate))
                result |= rejection.reason;
        return result;
    }

    void restrict_readers(const Bridge& bridge, Mask left, Mask right, Mask left_ok,
                          Mask right_ok) {
        for (Mask scan = left & ~left_ok; scan;) {
            const int p = take(scan);
            readers[bridge.left][p] = because([&](const auto& c) { return c.left == p; });
        }
        for (Mask scan = right & ~right_ok; scan;) {
            const int p = take(scan);
            readers[bridge.right][p] = because([&](const auto& c) { return c.right == p; });
        }
    }

    void restrict_support(Mask required, Mask possible, Mask must_enter, Mask must_leave) {
        for (Mask scan = must_enter & ~required; scan;) {
            const int p = take(scan);
            trace.entered[absolute(p)] = because([&](const auto& c) { return !(c.required & bit(p)); });
        }
        for (Mask scan = must_leave & possible; scan;) {
            const int p = take(scan);
            trace.left[absolute(p)] = because([&](const auto& c) { return !(c.excluded & bit(p)); });
        }
    }

    void restrict_arrows(int p, Mask before, Mask after) {
        for (Mask scan = before & ~after; scan;) {
            const int q = take(scan);
            trace.arrows[absolute(p)][absolute(q)] = because([&](const auto& c) {
                for (const auto& [source, target] : c.arrows)
                    if (source == p)
                        return target == q;
                return true;
            });
        }
    }

    bool fail(Mask proof) const {
        trace.conflict = gauge | proof;
        trace.phase = 1;
        return false;
    }
};

public:
    int explain_root(unsigned char* digest, uint64_t* proof, int* phase) {
        if (!supplied_space)
            throw std::runtime_error("Explanation requires the fixed space coordinate");
        trace = std::make_unique<Trace>();
        trace->input = initial.required_move | (full & ~initial.possible_move);
        trace->action_reasons.resize(events.size());
        for (Mask scan = initial.required_move; scan;) {
            const int p = take(scan);
            trace->entered[p] = bit(p);
        }
        for (Mask scan = full & ~initial.possible_move; scan;) {
            const int p = take(scan);
            trace->left[p] = bit(p);
        }
        const int verdict = check_root(digest);
        const Mask cause = trace->conflict;
        proof[0] = static_cast<uint64_t>(cause);
        proof[1] = static_cast<uint64_t>(cause >> 64);
        *phase = trace->phase;
        trace.reset();
        return verdict;
    }
private:
