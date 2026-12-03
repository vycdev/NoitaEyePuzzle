// Append to the original historical Data definition with platform clock replaced.
// Reverse visitation makes lexicographic first-witness verification independent.
int main(int argc, char** argv) {
    if (argc != 2) throw runtime_error("expected original-format input");
    const double begin = awake();
    Data data(argv[1]);
    Key key = data.planted;
    vector<int> truth, tokens;
    if (!data.eval(key, truth, false)) throw runtime_error("planted key failed");
    using Witness = array<int, 3>;
    array<map<vector<int>, Witness>, 2> catalogues;
    array<uint64_t, 2> tested{}, covered{};
    bool complete = true;
    for (auto reader = data.sites.rbegin(); reader != data.sites.rend() && complete; ++reader) {
        int site = *reader;
        const Action original = data.planted.act[site];
        auto choices = data.domain(site);
        for (auto move = choices.rbegin(); move != choices.rend(); ++move) {
            if (awake() - begin >= 90.0) {
                complete = false;
                break;
            }
            if (*move == original) continue;
            int different_count = original.active() != move->active();
            ++tested[different_count];
            key.act[site] = *move;
            if (!data.eval(key, tokens, false)) continue;
            ++covered[different_count];
            if (tokens != truth) {
                catalogues[different_count][tokens] = {site, move->u, move->v};
            }
        }
        key.act[site] = original;
    }
    cout << "{\"complete\":" << complete << ",\"cpu_seconds\":" << awake() - begin << ",\"catalogues\":[";
    for (int kind = 0; kind < 2; ++kind) {
        if (kind) cout << ',';
        cout << "{\"tested\":" << tested[kind] << ",\"covered\":" << covered[kind] << ",\"rows\":[";
        bool first = true;
        for (const auto& [vector, witness] : catalogues[kind]) {
            if (!first) cout << ',';
            first = false;
            cout << "{\"vector\":\"";
            for (int site : vector) {
                cout << "0123456789abcdef"[site >> 4] << "0123456789abcdef"[site & 15];
            }
            cout << "\",\"witness\":";
            arr(cout, witness);
            cout << '}';
        }
        cout << "]}";
    }
    cout << "]}\n";
}
