// Instrument the step 1283 letter-model search without altering its proposals or score.
#define main tq1283_original_main
#include "tq1283_search.cpp"
#undef main

void load_packet(const char* path, int& total, int& known) {
    ifstream input(path);
    input >> n >> a >> m;
    rs.resize(a);
    lookup.assign(n, -1);
    for (int j = 0; j < a; ++j) {
        input >> rs[j];
        lookup.at(rs[j]) = j;
    }
    ct.resize(m);
    crib.resize(m);
    for (int b = 0; b < m; ++b) {
        int length = 0;
        input >> length;
        total += length;
        ct[b].resize(length);
        crib[b].resize(length);
        for (int& glyph : ct[b]) input >> glyph;
        for (int& letter : crib[b]) {
            input >> letter;
            known += letter >= 0;
        }
    }
    if (!input) throw runtime_error("Incomplete practice packet");
}

int main(int argc, char** argv) {
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    if (argc != 7) return 1;
    auto start = Clock::now();
    const string mode = argv[1], output = argv[4];
    int total = 0, known = 0;
    load_packet(argv[2], total, known);
    lp.resize(27 + 27*27 + 27*27*27 + 27*27*27*27);
    ifstream lm(argv[3], ios::binary);
    if (!lm.read(reinterpret_cast<char*>(lp.data()), lp.size()*sizeof(double))) return 2;

    if (mode == "keyed") {
        ifstream witness(argv[5]);
        Key key{vector<int>(n), vector<vector<int>>(a, vector<int>(n))};
        for (int& glyph : key.q) witness >> glyph;
        for (auto& row : key.t) for (int& site : row) witness >> site;
        if (!witness) return 3;
        const Eval e = evaluate(key, true);
        if (e.known != known || e.valid != total || direct(e.text, key) != ct) return 4;
        save(output, key, e, 0, 0, 0, 0, 0);
        return 0;
    }
    if (mode != "search") return 5;

    const double cap = stod(argv[5]);
    rng.seed(stoull(argv[6]));
    ofstream trace(output + ".trace");
    trace.exceptions(ios::badbit | ios::failbit);
    trace.precision(17);
    Key current = randomkey(), score_key = current, near_key = current;
    Eval ce = evaluate(current), best = ce, near = ce;
    long long iterations = 0, accepted = 0;
    int restarts = 0;
    double near_when = 0, last_log = 0;
    auto elapsed = [&]() { return chrono::duration<double>(Clock::now() - start).count(); };
    auto complete = [&](const Eval& e) { return e.known == known && e.valid == total; };
    auto record = [&](const Key& key, const Eval& e) {
        if (e.known > near.known || (e.known == near.known && e.score > near.score)) {
            near_key = key;
            near = e;
            near_when = elapsed();
        }
    };
    auto checkpoint = [&](double now) {
        trace << now << ' ' << iterations << ' ' << known-near.known << ' '
              << near.valid << ' ' << best.known << ' ' << near_when;
        for (int glyph : near_key.q) trace << ' ' << glyph;
        for (const auto& row : near_key.t) for (int site : row) trace << ' ' << site;
        trace << endl;
        last_log = now;
    };
    checkpoint(0);
    bool found = complete(ce);
    while (!found && elapsed() < cap) {
        const double phase = (iterations % 100000) / 100000.;
        const double temperature = 8. * pow(.025, phase);
        if (iterations && iterations % 100000 == 0) {
            ++restarts;
            current = restarts % 4 ? score_key : randomkey();
            ce = evaluate(current);
            record(current, ce);
            if (complete(ce)) { found = true; break; }
        }
        Key candidate = iterations % 2048 == 2047
            ? fitnames(current, evaluate(current, true).text) : mutate(current);
        const Eval ne = evaluate(candidate);
        record(candidate, ne);
        const double delta = ne.score - ce.score;
        ++iterations;
        if (complete(ne) || delta >= 0 || uniform() < exp(max(-700., delta/temperature))) {
            current = move(candidate);
            ce = ne;
            ++accepted;
        }
        if (ce.score > best.score) {
            best = ce;
            score_key = current;
        }
        found = complete(ce);
        const double now = elapsed();
        if (now - last_log >= 30.) checkpoint(now);
    }
    if (found) {
        near_key = current;
        near = ce;
        near_when = elapsed();
    }
    const double now = elapsed();
    checkpoint(now);
    const Eval final = evaluate(near_key, true);
    save(output, near_key, final, iterations, accepted, restarts, now, near_when);
    return 0;
}
