    // Return only the fixed-point memberships. This entry never calls search.
    std::tuple<char, uint64_t, Mask, Mask> census_root() {
        if (stop())
            return {'C', 0, 0, 0};
        if (static_impossible)
            return {'R', 0, 0, 0};
        State state = initial;
        Move move;
        ++nodes;
        const bool survives = propagate(state, move);
        if (stop())
            return {'C', nodes, 0, 0};
        if (!survives)
            return {'R', nodes, 0, 0};
        return {'S', nodes, state.required_move, state.possible_move};
    }

