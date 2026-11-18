// Included inside Solver. An individual glyph's transport supplies necessary
// conditions on a whole row even when the trajectory permutations are open.
static constexpr unsigned projection_limit = 131072;
static constexpr unsigned shortlist_size = 3;
static constexpr int projection_passes = 4;
static constexpr unsigned whole_move_limit = 24;
static constexpr unsigned window_span = 6;
static constexpr unsigned window_limit = 128;
static constexpr int endpoint_limit = 4;

bool transport = false;
uint64_t projected_rows = 0, projected_rejections = 0, projected_constraints = 0;
uint64_t whole_decisions = 0, bucket_decisions = 0, transport_failures = 0;
int deepest_planted = -1;

struct GlyphPair {
    Mask before, after, baseline;
};
struct RepeatWindow {
    array<int, window_span> links{};
    unsigned length = 0;
};
struct GlyphWindow {
    array<Mask, window_span + 1> positions{};
    int glyph = 0;
    const RepeatWindow* window = nullptr;
};
struct RowProjection {
    int letter = -1;
    vector<MoveRow> rows;
};
vector<vector<RepeatWindow>> repeat_windows;

Mask advance_mask(Mask sites) const {
    return ((sites << 1) & full) | (sites >> (n - 1));
}

Mask retreat_mask(Mask sites) const {
    return (sites >> 1) | ((sites & 1) << (n - 1));
}

void initialize_transport() {
    repeat_windows.resize(a);
    vector<int> incoming(adj.size(), -1);
    for (int id = 0; id < int(links.size()); ++id) incoming[links[id].c] = id;
    for (int id = 0; id < int(links.size()); ++id) {
        const int letter = links[id].f;
        if (letter == 0) continue;
        RepeatWindow window;
        window.links[window.length++] = id;
        for (int prev = incoming[links[id].b]; prev >= 0 && window.length < window_span;
             prev = incoming[links[prev].b]) {
            window.links[window.length++] = prev;
            if (links[prev].f == letter) {
                repeat_windows[letter].push_back(window);
                break;
            }
        }
    }
}

vector<GlyphPair> local_pairs(int letter) {
    vector<GlyphPair> pairs;
    Mask fixed_baseline = 0;
    vector<pair<int, int>> fixed_moved;
    for (int site = 0; site < n; ++site) {
        const Mask domain = d[ix(letter, site)];
        if (pc(domain) != 1) continue;
        const int old = bit(domain);
        if (old == (site + 1) % n) fixed_baseline |= Mask(1) << site;
        else fixed_moved.emplace_back(site, old);
    }
    for (int id : adj[letter]) {
        const auto link = links[id];
        const Mask* before = d.data() + ix(link.b, 0, true);
        const Mask* after = d.data() + ix(link.c, 0, true);
        for (int glyph = 0; glyph < n; ++glyph) {
            const Mask baseline = after[glyph] & retreat_mask(before[glyph]);
            if ((baseline & fixed_baseline) || pc(baseline) > 4) continue;
            const bool has_fixed_witness = any_of(fixed_moved.begin(), fixed_moved.end(),
                [&](const auto& arc) {
                    return (after[glyph] & (Mask(1) << arc.first)) &&
                           (before[glyph] & (Mask(1) << arc.second));
                });
            if (!has_fixed_witness) pairs.push_back({before[glyph], after[glyph], baseline});
        }
    }
    sort(pairs.begin(), pairs.end(), [&](const GlyphPair& x, const GlyphPair& y) {
        return make_tuple(pc(x.baseline), pc(x.before) * pc(x.after), x.before, x.after)
             < make_tuple(pc(y.baseline), pc(y.before) * pc(y.after), y.before, y.after);
    });
    pairs.erase(unique(pairs.begin(), pairs.end(), [](const GlyphPair& x, const GlyphPair& y) {
        return x.before == y.before && x.after == y.after;
    }), pairs.end());
    return pairs;
}

vector<GlyphWindow> short_windows(int letter) {
    vector<GlyphWindow> queries;
    for (const auto& window : repeat_windows[letter]) {
        const auto first = links[window.links[window.length - 1]];
        const auto last = links[window.links[0]];
        for (int glyph = 0; glyph < n; ++glyph) {
            const Mask before = d[ix(first.b, glyph, true)];
            const Mask after = d[ix(last.c, glyph, true)];
            if (pc(before) > endpoint_limit || pc(after) > endpoint_limit) continue;
            GlyphWindow query;
            query.window = &window;
            query.glyph = glyph;
            query.positions[0] = after;
            for (unsigned step = 0; step < window.length; ++step) {
                query.positions[step + 1] = d[ix(links[window.links[step]].b, glyph, true)];
            }
            queries.push_back(query);
        }
    }
    auto order = [&](const GlyphWindow& query) {
        const auto& window = *query.window;
        return make_tuple(pc(query.positions[0]) * pc(query.positions[window.length]),
                          window.length, window.links[0], query.glyph);
    };
    sort(queries.begin(), queries.end(), [&](const GlyphWindow& x, const GlyphWindow& y) {
        return order(x) < order(y);
    });
    if (queries.size() > window_limit) queries.resize(window_limit);
    return queries;
}

struct RowArcs {
    Mask moved = 0;
    array<int, 4> from{}, to{};
    int size = 0;
};

RowArcs row_arcs(MoveRow row) {
    RowArcs arcs;
    arcs.size = row.size();
    for (int j = 0; j < arcs.size; ++j) {
        arcs.from[j] = row.site(j);
        arcs.to[j] = (row.site(MoveRow::image[row.kind()][j]) + 1) % n;
        arcs.moved |= Mask(1) << arcs.from[j];
    }
    return arcs;
}

bool supports_pair(const GlyphPair& query, const RowArcs& arcs) {
    if (query.baseline & ~arcs.moved) return true;
    for (int j = 0; j < arcs.size; ++j) {
        if ((query.after & (Mask(1) << arcs.from[j])) &&
            (query.before & (Mask(1) << arcs.to[j]))) return true;
    }
    return false;
}

bool supports_window(const GlyphWindow& query, const RowArcs& arcs, int letter) {
    Mask current = query.positions[0];
    const auto& window = *query.window;
    for (unsigned step = 0; step < window.length; ++step) {
        const int x = links[window.links[step]].f;
        const Mask target = query.positions[step + 1];
        if (x == letter) {
            Mask previous = advance_mask(current & ~arcs.moved);
            for (int j = 0; j < arcs.size; ++j) {
                if (current & (Mask(1) << arcs.from[j])) previous |= Mask(1) << arcs.to[j];
            }
            current = previous & target;
        } else {
            const Mask* forward = d.data() + ix(x, 0);
            current = reached(forward, forward + n, current, target);
        }
        if (!current) return false;
    }
    return true;
}

bool project_letter(int letter, uint32_t expected, vector<MoveRow>& result) {
    const auto pairs = local_pairs(letter);
    const auto windows = short_windows(letter);
    projected_constraints += pairs.size() + windows.size();
    result.reserve(expected);
    uint32_t tested = 0;
    moves.for_each_supported_row(letter, [&](MoveRow row) {
        if ((++tested & 1023) == 0) check_clock();
        const RowArcs arcs = row_arcs(row);
        for (const auto& query : pairs) if (!supports_pair(query, arcs)) return;
        for (const auto& query : windows) if (!supports_window(query, arcs, letter)) return;
        result.push_back(row);
    });
    if (tested != expected) throw runtime_error("whole-move enumeration count disagreement");
    projected_rows += tested;
    projected_rejections += tested - result.size();
    return !result.empty();
}

bool intersect_projection(const RowProjection& projection, bool& shrank) {
    array<Mask, 83> supported{};
    Mask always_moved = full;
    for (MoveRow row : projection.rows) {
        const RowArcs arcs = row_arcs(row);
        always_moved &= arcs.moved;
        for (int j = 0; j < arcs.size; ++j) supported[arcs.from[j]] |= Mask(1) << arcs.to[j];
    }
    for (int r = 0; r < n; ++r) {
        if (!(always_moved & (Mask(1) << r))) supported[r] |= Mask(1) << ((r + 1) % n);
        const int cell = ix(projection.letter, r);
        if ((d[cell] & supported[r]) != d[cell]) shrank = true;
        if (!reduce(cell, supported[r])) return false;
    }
    return true;
}

bool still_allowed(int letter, MoveRow row) {
    for (int site = 0; site < n; ++site) {
        if (!(d[ix(letter, site)] & (Mask(1) << ((row[site] + 1) % n)))) return false;
    }
    return true;
}

bool refine_rows(RowProjection& choice) {
    for (int pass = 0; pass < projection_passes; ++pass) {
        vector<pair<uint32_t, int>> ranked;
        for (int x = 1; x < a; ++x) {
            if (!freq[x]) continue;
            bool open = false;
            for (int r = 0; r < n; ++r) {
                if (pc(d[ix(x, r)]) > 1) { open = true; break; }
            }
            if (!open) continue;
            const auto count = legalcount(x);
            if (count > 1 && count <= projection_limit) ranked.emplace_back(count, x);
        }
        auto order = [&](const auto& item) {
            return make_tuple(item.first, -knownfreq[item.second], item.second);
        };
        sort(ranked.begin(), ranked.end(), [&](const auto& x, const auto& y) { return order(x) < order(y); });
        if (ranked.size() > shortlist_size) ranked.resize(shortlist_size);
        vector<RowProjection> projections;
        for (const auto& [count, letter] : ranked) {
            projections.push_back({letter, {}});
            if (!project_letter(letter, count, projections.back().rows)) return false;
        }
        bool shrank = false;
        for (const auto& projection : projections) {
            if (!intersect_projection(projection, shrank)) return false;
        }
        if (shrank && !propagate()) return false;
        if (shrank && pass + 1 < projection_passes) continue;

        choice = RowProjection{};
        for (auto& projection : projections) {
            auto& rows = projection.rows;
            if (shrank) {
                rows.erase(remove_if(rows.begin(), rows.end(), [&](MoveRow row) {
                    return !still_allowed(projection.letter, row);
                }), rows.end());
                if (rows.empty()) return false;
            }
            if (rows.size() == 1 && fixed_row(projection.letter)) continue;
            auto score = [&](const RowProjection& item) {
                return make_tuple(item.rows.size(), -knownfreq[item.letter], item.letter);
            };
            if (choice.letter < 0 || score(projection) < score(choice)) choice = std::move(projection);
        }
        return true;
    }
    throw runtime_error("unreachable projection pass");
}

bool fixed_row(int letter) {
    for (int r = 0; r < n; ++r) if (pc(d[ix(letter, r)]) != 1) return false;
    return true;
}

bool assign_move(int letter, MoveRow row) {
    for (int r = 0; r < n; ++r) {
        if (!assign(letter, r, (row[r] + 1) % n)) return false;
    }
    return true;
}

tuple<int, int, bool> split_rows(const RowProjection& projection) {
    array<array<unsigned, 83>, 83> arc_counts{};
    for (MoveRow row : projection.rows) {
        const RowArcs arcs = row_arcs(row);
        for (int j = 0; j < arcs.size; ++j) ++arc_counts[arcs.from[j]][arcs.to[j]];
    }
    const int count = int(projection.rows.size());
    int best_delta = count, cell = -1, target = -1, support_count = 0;
    for (int r = 0; r < n; ++r) for (int y = 0; y < n; ++y) {
        const int present = arc_counts[r][y];
        if (present == 0 || present == count) continue;
        const int delta = abs(count - 2 * present);
        if (delta >= best_delta) continue;
        best_delta = delta;
        cell = ix(projection.letter, r);
        target = y;
        support_count = present;
    }
    if (cell < 0) throw runtime_error("indistinguishable whole-move candidates");
    return {cell, target, 4 * support_count >= count};
}

void save_transport() {
    ofstream report(out + ".transport.json");
    report << "{\"projected_rows\":" << projected_rows
           << ",\"projected_rejections\":" << projected_rejections
           << ",\"projected_constraints\":" << projected_constraints
           << ",\"whole_decisions\":" << whole_decisions << ",\"bucket_decisions\":" << bucket_decisions
           << ",\"transport_failures\":" << transport_failures
           << ",\"deepest_planted_expansion\":" << deepest_planted << "}\n";
}
