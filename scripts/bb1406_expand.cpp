// Add legal action rows to the unchanged bank for a synthetic practice puzzle.
#define main frozen_bank_builder
#include "b2_1358_banks.cpp"
#undef main

Bank readbank(const string& path) {
    ifstream in(path);
    int cards, letters;
    in >> cards >> letters;
    if (cards != n || letters != a) throw runtime_error("bad bank header");
    Bank result(a);
    for (auto& group : result) {
        int count;
        in >> count;
        for (int i = 0; i < count; ++i) {
            vector<int> row(n);
            for (int& value : row) in >> value;
            group.insert(row);
        }
        if (!in || group.size() != size_t(count)) throw runtime_error("bad bank group");
    }
    return result;
}

int moved(const vector<int>& row) {
    int count = 0;
    for (int i = 0; i < n; ++i) count += row[i] != i;
    return count;
}

void add_neighbors(set<vector<int>>& out, const set<vector<int>>& input, int letter) {
    for (const auto& seed : input) {
        if (moved(seed) == 0) continue;
        for (int x = 0; x < n; ++x) {
            for (int y = x + 1; y < n; ++y) {
                if (seed[x] == x && seed[y] == y) continue;
                auto candidate = conj(seed, x, y);
                if (rowlegal(candidate, letter)) out.insert(std::move(candidate));
            }
        }
    }
}

int main(int argc, char** argv) {
    if (argc != 8) return 2;
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    load_rowpool_packet(argv[1], argv[2]);
    bool bridge = string(argv[3]) == "bridge";
    if (!bridge && string(argv[3]) != "types") return 3;
    auto frozen = readbank(argv[4]);
    auto core = readbank(argv[5]);
    auto all = universe();
    Bank relaxed = frozen;
    for (int j = 1; j < a; ++j) {
        array<bool, 5> present{};
        for (const auto& row : core[j]) present[moved(row)] = true;
        bool degenerate = core[j].size() < 20;
        int anchor = (rs[j] + n - 1) % n;
        for (const auto& row : all) {
            if (!(degenerate || !present[moved(row)])) continue;
            int previous = int(find(row.begin(), row.end(), anchor) - row.begin());
            if (lookup[previous] == -1) relaxed[j].insert(row);
        }
        if (bridge && !degenerate) add_neighbors(relaxed[j], core[j], j);
    }
    savebank(argv[6], relaxed);
    ofstream receipt(argv[7]);
    for (const auto& group : relaxed) receipt << group.size() << ' ';
    receipt << '\n';
}
