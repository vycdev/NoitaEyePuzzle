    // A moved site s excludes readers at s and s-1. A mandatory reader r
    // excludes moves at r and r+1. Both masks use cyclic physical coordinates.
    bool propagate_guard(State& s, bool& changed) const {
        const Mask readers = s.possible_sites & ~(s.required_move | right(s.required_move));
        Mask fixed_readers = s.required_sites;
        for (int x = 0; x < a; ++x) {
            const Mask domain = s.names[x] & readers;
            if (!domain)
                return false;
            changed |= domain != s.names[x];
            s.names[x] = domain;
            if (one(domain))
                fixed_readers |= domain;
        }
        const Mask support = s.possible_move & ~(fixed_readers | left(fixed_readers));
        if ((fixed_readers & ~readers) || (s.required_move & ~support) || count(support) < width)
            return false;
        changed |= readers != s.possible_sites || support != s.possible_move;
        s.possible_sites = readers;
        s.possible_move = support;
        return true;
    }
