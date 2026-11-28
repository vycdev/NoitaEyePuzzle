struct MoveProof {
    Solver& solver;
    Trace& trace;
    const Mask full;
    Trace::Values occupied{};
    Mask required{}, possible{};

    explicit MoveProof(Solver& solver)
        : solver(solver), trace(*solver.trace), full(solver.full) {}

    bool fail(Mask reason) {
        trace.phase = 2;
        trace.conflict = reason;
        return false;
    }

    void support(const State& state) {
        required = state.required_move;
        possible = state.possible_move;
        if (count(possible) == solver.width) {
            const Mask reason = Trace::collect(trace.left, full & ~possible);
            for (Mask scan = possible & ~required; scan;)
                trace.entered[take(scan)] = reason;
            required = possible;
        }
        if (count(required) == solver.width) {
            const Mask reason = Trace::collect(trace.entered, required);
            for (Mask scan = possible & ~required; scan;)
                trace.left[take(scan)] = reason;
            possible = required;
        }
    }

    void restrict_row(const State& state, int p, Mask busy, Mask domain) {
        const Mask here = bit(p);
        const int spare = solver.width - count(required);
        for (Mask scan = state.move_domains[p] & ~domain; scan;) {
            const int q = take(scan);
            const Mask target = bit(q);
            std::optional<Mask> best;
            auto consider = [&](Mask why) {
                if (!best || count(why) < count(*best))
                    best = why;
            };
            if (state.push[p] >= 0) {
                assert(q != state.push[p]);
                consider(trace.forced[p]);
            } else if (q == p) {
                if (required & here)
                    consider(trace.entered[p]);
                if (busy & here)
                    consider(occupied[p]);
            } else {
                if (!(possible & here))
                    consider(trace.left[p]);
                if (!(possible & target))
                    consider(trace.left[q]);
                if (busy & target)
                    consider(occupied[q]);
                if (!best && spare == 1 && !(required & (here | target)))
                    consider(Trace::collect(trace.entered, required));
            }
            assert(best);
            trace.arrows[p][q] = *best;
        }
    }

    void force_arrow(int p, int q) {
        trace.forced[p] = Trace::collect(trace.arrows[p], full & ~bit(q));
    }
};
