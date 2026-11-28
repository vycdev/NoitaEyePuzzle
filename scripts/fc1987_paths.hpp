// Included in the step-1982 Solver in place of its glyph_pass.
// Backwards keeps the last glyph's exact domains. Forward keeps the exact
// outgoing masks and still visits every space that can learn an arrow.
struct PathCell {
    int parent, child, sibling, glyph, clue;
};
std::vector<PathCell> path_cells;
std::array<std::vector<int>, Cards> path_glyphs;
std::array<std::vector<int>, Letters> path_clues;
std::vector<uint64_t> backward_dirty, forward_dirty, space_cells;
Domains backward_names{};
Mask backward_space{}, last_path_root{};
int last_path_glyph = -1;

void index_paths() {
    path_cells.resize(events.size());
    backward_dirty.resize((events.size() + 63) / 64);
    forward_dirty.resize(backward_dirty.size());
    space_cells.resize(backward_dirty.size());
    for (int v = 0; v < static_cast<int>(events.size()); ++v) {
        const auto& e = events[v];
        path_cells[v] = {e.parent, e.children.empty() ? -1 : e.children.front(), -1,
                         e.glyph, e.clue};
        path_glyphs[e.glyph].push_back(v);
        if (e.clue >= 0)
            path_clues[e.clue].push_back(v);
    }
    for (const auto& e : events)
        for (size_t i = 1; i < e.children.size(); ++i)
            path_cells[e.children[i - 1]].sibling = e.children[i];
}

static void mark_path(std::vector<uint64_t>& dirty, int v) {
    dirty[v / 64] |= uint64_t{1} << (v % 64);
}

template <int ring>
Mask path_left(Mask value) const {
    if constexpr (ring == Cards)
        return ((value << 1) & (bit(Cards) - 1)) | (value >> (Cards - 1));
    return left(value);
}

template <int ring>
bool run_path_pass(State& s, const Move& move, int g, bool& changed) {
    ++glyph_passes;
    const Mask sp = s.names[a - 1];
    const Mask forced_space = one(sp) ? sp : 0;
    const Mask regular_sites = s.possible_sites & ~forced_space;
    const bool first_glyph = last_path_glyph < 0;
    const bool rebuild = first_glyph || backward_space != sp;
    if (first_glyph) {
        std::fill(space_cells.begin(), space_cells.end(), 0);
        std::fill(forward_dirty.begin(), forward_dirty.end(), 0);
        std::fill(backward_dirty.begin(), backward_dirty.end(), 0);
    }

    auto visit_backward = [&](int v) {
        const auto& cell = path_cells[v];
        Mask child = full;
        for (int next = cell.child; next >= 0; next = path_cells[next].sibling)
            child &= viable[next];
        if (!child)
            return false;
        const auto actions = s.action[v];
        const bool reading = cell.glyph == g;
        Mask o = 0, p = 0;
        if (actions & Normal) {
            Mask allowed = reading ? regular_sites : full;
            if (cell.clue >= 0 && cell.clue != a - 1) {
                const Mask named = s.names[cell.clue];
                allowed &= reading ? named : ~backward_names[cell.clue];
            }
            o = path_left<ring>(child) & allowed;
        }
        if (actions & Space) {
            const Mask allowed = reading ? sp : (full ^ forced_space);
            p = path_left<ring>(move.apply(child, move.backward, full)) & allowed;
        }
        const Mask domain = o | p;
        if (!domain)
            return false;
        if (!first_glyph && (o != ordinary[v] || p != separator[v]))
            mark_path(forward_dirty, v);
        if (!rebuild && domain != viable[v] && cell.parent >= 0)
            mark_path(backward_dirty, cell.parent);
        ordinary[v] = o;
        separator[v] = p;
        viable[v] = domain;
        return true;
    };
    for (int x = 0; x < a - 1; ++x) {
        const Mask singleton = one(s.names[x]) ? s.names[x] : 0;
        if (!rebuild && singleton != backward_names[x])
            for (const int v : path_clues[x])
                mark_path(backward_dirty, v);
        backward_names[x] = singleton;
    }
    if (rebuild) {
        std::fill(backward_dirty.begin(), backward_dirty.end(), 0);
        for (int v = static_cast<int>(events.size()) - 1; v >= 0; --v)
            if (!visit_backward(v))
                return false;
    } else {
        for (const int glyph : {last_path_glyph, g})
            for (const int v : path_glyphs[glyph])
                mark_path(backward_dirty, v);
        for (int word = static_cast<int>(backward_dirty.size()) - 1; word >= 0; --word) {
            auto& bits = backward_dirty[word];
            while (bits) {
                const int index = 63 - std::countl_zero(bits);
                bits ^= uint64_t{1} << index;
                if (!visit_backward(64 * word + index))
                    return false;
            }
        }
    }
    backward_space = sp;
    last_path_glyph = g;

    Mask root = s.reset[g];
    for (const int v : roots)
        root &= viable[v];
    if (!root)
        return false;
    changed |= root != s.reset[g];
    s.reset[g] = root;
    if (!first_glyph && root != last_path_root)
        for (const int v : roots)
            mark_path(forward_dirty, v);
    last_path_root = root;

    auto visit_forward = [&](int v) {
        const auto& cell = path_cells[v];
        const Mask from = cell.parent < 0 ? root : after[cell.parent];
        const Mask o = from & ordinary[v], p = from & separator[v];
        const auto reduced = static_cast<unsigned char>((o ? Normal : 0) | (p ? Space : 0));
        if (!reduced)
            return false;
        if (s.action[v] != reduced) {
            s.action[v] = reduced;
            changed = true;
            ++forced_actions;
            mark_path(backward_dirty, v);
        }
        if (cell.child >= 0) {
            const Mask advanced = right(p);
            if (!move.complete && reduced == Space) {
                mark_path(space_cells, v);
                if (!learn_at_space(s, move, v, advanced, changed))
                    return false;
            }
            const Mask next = right(o) | move.apply(advanced, move.forward, full);
            if (!first_glyph && next != after[v])
                for (int child = cell.child; child >= 0; child = path_cells[child].sibling)
                    mark_path(forward_dirty, child);
            after[v] = next;
        }
        if (cell.glyph == g) {
            read_sites[v] = o | p;
            if (!o) {
                const Mask possible_space = s.names[a - 1] & p;
                if (!possible_space)
                    return false;
                changed |= possible_space != s.names[a - 1];
                s.names[a - 1] = possible_space;
            }
            if (cell.clue >= 0) {
                const Mask named = s.names[cell.clue] & read_sites[v];
                if (!named)
                    return false;
                changed |= named != s.names[cell.clue];
                s.names[cell.clue] = named;
            }
            if (one(read_sites[v])) {
                s.bound_reads |= read_sites[v];
                if (!(s.required_sites & read_sites[v])) {
                    s.required_sites |= read_sites[v];
                    changed = true;
                }
                peak_bound_reads = std::max(peak_bound_reads, count(s.bound_reads));
            }
        }
        return true;
    };
    if (first_glyph) {
        for (int v = 0; v < static_cast<int>(events.size()); ++v)
            if (!visit_forward(v))
                return false;
    } else {
        for (const int v : path_glyphs[g])
            mark_path(forward_dirty, v);
        // Space cells can tighten support or an arrow even when their
        // incoming path is unchanged. Replay those effects in event order.
        for (size_t word = 0; word < forward_dirty.size(); ++word) {
            auto& bits = forward_dirty[word];
            bits |= space_cells[word];
            while (bits) {
                const int index = std::countr_zero(bits);
                bits &= bits - 1;
                if (!visit_forward(static_cast<int>(64 * word + index)))
                    return false;
            }
        }
    }
    return true;
}

bool glyph_pass(State& s, const Move& move, int glyph, bool& changed) {
    if (n == Cards)
        return run_path_pass<Cards>(s, move, glyph, changed);
    return run_path_pass<0>(s, move, glyph, changed);
}
