// First-hidden reader constraints for the synthetic L1249 card puzzle.
// Included inside the pinned frontier's Solver.
struct FirstRead {
    int message, offset, cell;
    vector<double> score;
};
vector<FirstRead> first_reads;
Mask first_reader_sites = 0;
bool text_first = false, audit_toy_keys = false;
size_t text_limit = 0;
uint64_t first_branches = 0, first_candidates = 0, first_prunes = 0;
uint64_t first_empty = 0, hidden_expanded = 0, ordinary_hidden_expanded = 0;
ofstream text_trace;

void add_first_read_decks() {
    map<pair<int, int>, int> successors;
    for (auto link : links) successors.emplace(make_pair(link.b, link.f), link.c);
    for (int site : readers) first_reader_sites |= Mask(1) << site;

    // Work after loading the old prefix trie. Each endpoint has the same
    // all-different constraint as the other decks, even when decks are shared.
    for (int b = 0; b < int(knowntext.size()); ++b) {
        const auto& crib = knowntext[b];
        auto first = find(crib.begin(), crib.end(), -1);
        if (first == crib.end()) continue;
        if (any_of(first, crib.end(), [](int x) { return x >= 0; }))
            throw runtime_error("text-first requires a contiguous prefix");
        const int offset = int(first - crib.begin());
        int deck = a;
        for (int t = 0; t < offset; ++t) {
            const auto key = make_pair(deck, crib[t]);
            auto edge = successors.find(key);
            if (edge == successors.end()) {
                if (t + 1 != offset) throw runtime_error("missing prefix trajectory");
                const int next = int(adj.size());
                const int link = int(links.size());
                successors.emplace(key, next);
                adj.emplace_back();
                links.push_back({deck, crib[t], next});
                adj[deck].push_back(link);
                adj[crib[t]].push_back(link);
                adj[next].push_back(link);
                deck = next;
            } else {
                deck = edge->second;
            }
        }
        FirstRead read{b, offset, ix(deck, fullcipher[b][offset], true), {}};
        vector<int> prefix(crib.begin(), first);
        for (int x = 0; x < a; ++x) read.score.push_back(Sletter(prefix, x));
        first_reads.push_back(std::move(read));
    }

    // Link schedule indices are relative to the permutation count.
    clearq();
    d.resize(adj.size() * 2 * n, full);
    dirty.assign(adj.size() + links.size(), 0);
    for (int id = 0; id < int(dirty.size()); ++id) schedule(id);
}

bool constrain_first_reads() {
    for (const auto& read : first_reads)
        if (!reduce(read.cell, first_reader_sites)) return false;
    return propagate();
}

const FirstRead& least_supported_first_read() {
    return *min_element(first_reads.begin(), first_reads.end(),
        [&](const FirstRead& left, const FirstRead& right) {
            return pc(d[left.cell]) < pc(d[right.cell]);
        });
}

vector<int> ranked_first_sites(const FirstRead& read) {
    vector<int> sites;
    for (Mask options = d[read.cell]; options; options &= options - 1)
        sites.push_back(bit(options));
    stable_sort(sites.begin(), sites.end(), [&](int left, int right) {
        return read.score[::lookup[left]] > read.score[::lookup[right]];
    });
    return sites;
}

void score_first_reads(Partial& partial_read) {
    for (const auto& read : first_reads) {
        if (int(partial_read.text[read.message].size()) > read.offset) continue;
        const Mask sites = d[read.cell];
        if (pc(sites) != 1) continue;
        const int letter = ::lookup[bit(sites)];
        if (letter < 0) throw runtime_error("text-first endpoint is outside the reader sites");
        partial_read.sum += read.score[letter];
        ++partial_read.decided;
    }
}

void audit_complete_keys() {
    if (elapsed() >= cap) throw Stop();
    for (int move = 0; move < a; ++move) {
        auto rows = legalrows(move);
        if (rows.size() <= 1) continue;
        const size_t mark = trail.size();
        for (int row : rows) {
            if (setrow(move, row) && propagate()) audit_complete_keys();
            undo(mark);
        }
        return;
    }
    for (int site = 0; site < n; ++site) {
        const int cell = ix(a, site);
        if (pc(d[cell]) <= 1) continue;
        const size_t mark = trail.size();
        for (Mask options = d[cell]; options; options &= options - 1) {
            if (reduce(cell, Mask(1) << bit(options)) && propagate()) audit_complete_keys();
            undo(mark);
        }
        return;
    }
    const auto before = certificates;
    leaf();
    if (certificates != before + 1)
        throw runtime_error("toy completion failed physical replay");
}

void text_stats() {
    ofstream result(out + ".textfirst.json.tmp");
    result << "{\"first_branches\":" << first_branches << ",\"first_candidates\":" << first_candidates
           << ",\"first_prunes\":" << first_prunes << ",\"first_empty\":" << first_empty
           << ",\"hidden_expanded\":" << hidden_expanded
           << ",\"ordinary_hidden_expanded\":" << ordinary_hidden_expanded << "}\n";
    result.close();
    rename((out + ".textfirst.json.tmp").c_str(), (out + ".textfirst.json").c_str());
    if (text_trace.is_open()) text_trace.flush();
}

void trace_offer(int64_t parent, int cell, Mask options, const FrontierTrace::Offer& offer) {
    if (text_trace.is_open())
        text_trace << "offer " << elapsed() << ' ' << parent << ' ' << cell << ' ' << options
                   << ' ' << offer.serial << ' ' << offer.decided << ' ' << offer.evicted << '\n';
}
