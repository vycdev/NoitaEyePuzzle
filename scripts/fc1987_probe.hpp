// Optional test interface. Hash the full set of root domains, or the state
// at the first contradiction. A refuted root has no consistent fixpoint.
public:
    int check_root(unsigned char* digest) {
        State state = initial;
        Move move;
        const bool accepted = !static_impossible && propagate(state, move);
        if (interrupted)
            return -1;
        if (digest) {
            std::vector<unsigned char> bytes;
            auto append = [&](const auto& value) {
                const auto* start = reinterpret_cast<const unsigned char*>(&value);
                bytes.insert(bytes.end(), start, start + sizeof(value));
            };
            append(state.reset);
            append(state.names);
            append(state.move_domains);
            append(state.push);
            append(state.possible_sites);
            append(state.required_sites);
            append(state.bound_reads);
            append(state.possible_move);
            append(state.required_move);
            bytes.insert(bytes.end(), state.action.begin(), state.action.end());
            CC_SHA256(bytes.data(), static_cast<CC_LONG>(bytes.size()), digest);
        }
        return accepted;
    }
