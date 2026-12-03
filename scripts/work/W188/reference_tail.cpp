// Appended to the historical absolute card-to-position decoder.
int main(int argc, char** argv) {
    if (argc != 2) throw runtime_error("expected historical-format ring input");
    const double begin = awake();
    Data data(argv[1]);
    Key key = data.planted;
    vector<int> origin, result;
    if (!data.eval(key, origin, false)) throw runtime_error("origin missed the bank");
    uint64_t tested = 0;
    array<uint64_t, 2> counts{};
    map<vector<int>, array<int, 3>> texts;
    for (auto reader = data.sites.rbegin(); reader != data.sites.rend(); ++reader) {
        const int site = *reader;
        auto possible = data.domain(site);
        for (auto action = possible.rbegin(); action != possible.rend(); ++action) {
            if (awake() - begin >= 55.0) throw runtime_error("reference CPU cap");
            if (*action == data.planted.act[site]) continue;
            ++tested;
            key.act[site] = *action;
            if (!data.eval(key, result, false)) continue;
            const bool visible = result != origin;
            ++counts[visible];
            cout << "A " << site << ' ' << action->u << ' ' << action->v << ' ' << visible << '\n';
            if (visible) texts[result] = {site, action->u, action->v};
        }
        key.act[site] = data.planted.act[site];
    }
    for (const auto& [text, action] : texts) {
        cout << "T " << action[0] << ' ' << action[1] << ' ' << action[2] << ' ';
        for (int site : text) {
            cout << "0123456789abcdef"[site >> 4] << "0123456789abcdef"[site & 15];
        }
        cout << '\n';
    }
    cout << "DONE " << tested << ' ' << counts[0] << ' ' << counts[1] << ' ' << texts.size() << ' '
         << awake() - begin << '\n';
}
