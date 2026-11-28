private:
    std::streampos masks_begin, masks_end;

public:
    bool can_reuse(std::istream& in, size_t begin, size_t end) const {
        // With a supplied space reader, the crib and bridges are independent
        // of the two membership rows. Keep other gauges on the normal path.
        if (!supplied_space || masks_begin != std::streamoff(begin) ||
            masks_end != std::streamoff(end))
            return false;
        try {
            const Mask must = read_mask(in), forbid = read_mask(in);
            std::string tail;
            return must == initial.required_move && (full ^ forbid) == initial.possible_move &&
                   !(in >> tail);
        } catch (const std::runtime_error&) {
            return false;
        }
    }

    bool reuse(std::istream& in, std::ostream& keys, std::ostream& progress,
               double new_cap, double deadline, uint64_t limit) {
        Mask must, forbid;
        try {
            must = read_mask(in);
            forbid = read_mask(in);
            std::string tail;
            if (in >> tail || (must & forbid))
                return false;
        } catch (const std::runtime_error&) {
            return false;
        }
        static_cast<RunFields&>(*this) = RunFields{};
        initial.required_move = must;
        initial.possible_move = full ^ forbid;
        out = keys;
        log = progress;
        cap = new_cap;
        stop_at = deadline;
        max_mechanics = limit;
        start_cpu = cpu();
        start_awake = awake();
        return true;
    }
