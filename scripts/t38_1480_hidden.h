// Rank tied practice-puzzle states by the first hidden letter in each message.
// Include inside Solver so the scorer uses the existing exact domain representation.
struct CribBoundary {
    int state, last_move, glyph;
    array<double, 32> reader_mass{};
};
vector<CribBoundary> boundaries;
Mask reader_mask = 0;

void prepare_boundary_scores() {
    map<pair<int, int>, int> successors;
    for (auto link : links) successors.emplace(make_pair(link.b, link.f), link.c);
    for (int site : readers) reader_mask |= Mask(1) << site;
    for (size_t b = 0; b < knowntext.size(); ++b) {
        const auto& crib = knowntext[b];
        auto first = find(crib.begin(), crib.end(), -1);
        if (first == crib.end()) continue;
        int known = int(first - crib.begin());
        int state = a;
        for (int t = 0; t + 1 < known; ++t) {
            auto edge = successors.find({state, crib[t]});
            if (edge == successors.end()) {
                state = -1;
                break;
            }
            state = edge->second;
        }
        if (state < 0) continue;
        CribBoundary boundary{state, known ? crib[known-1] : -1, fullcipher[b][known]};
        vector<int> context(crib.begin(), first);
        for (int x = 0; x < a; ++x)
            boundary.reader_mass[readers[x]] = exp(Sletter(context, x));
        boundaries.push_back(boundary);
    }
}

int16_t blank_priority() {
    if (boundaries.empty()) return 0;
    double score = 0;
    for (const auto& boundary : boundaries) {
        // State before the final known read, then the inverse of that move.
        // This union overestimates the supported first-hidden reader sites.
        Mask sites = d[ix(boundary.state, boundary.glyph, true)];
        if (boundary.last_move >= 0)
            sites = domain_union(d.data() + ix(boundary.last_move, 0, true), sites, full);
        sites &= reader_mask;
        if (!sites) return INT16_MIN;
        int count = pc(sites);
        double mass = 0;
        for (; sites; sites &= sites - 1)
            mass += boundary.reader_mass[bit(sites)];
        score += log(mass / count);
    }
    return int16_t(clamp(lround(512 * score / boundaries.size()), -32767L, 0L));
}
