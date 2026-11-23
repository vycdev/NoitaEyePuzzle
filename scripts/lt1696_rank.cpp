// Preserve the archived native proposal and report its complete L1249 ranking.
#define main archived_search_main
#include "tq1283_search.cpp"
#undef main
#include <iomanip>

struct Choice {
    double score;
    int order;
    vector<int> row;
};

int rankings(const string& input, const string& output, const string& truth) {
    ifstream f(input);
    f >> n >> a;
    rs.resize(a);
    lookup.assign(n, -1);
    for (int j = 0; j < a; ++j) {
        f >> rs[j];
        lookup[rs[j]] = j;
    }
    double value;
    for (int i = 0; i < n*n; ++i) f >> value;
    vector<int> id(n);
    iota(id.begin(), id.end(), 0);
    vector<vector<int>> target;
    if (!truth.empty()) {
        ifstream ref(truth);
        int ignored;
        for (int i = 0; i < n; ++i) ref >> ignored;
        target.assign(a, vector<int>(n));
        for (auto& row : target) for (int& x : row) ref >> x;
        if (!ref) return 4;
    }
    ofstream o(output);
    o << setprecision(17);
    auto better = [](const Choice& lhs, const Choice& rhs) {
        return lhs.score != rhs.score ? lhs.score > rhs.score : lhs.order < rhs.order;
    };
    for (int j = 0; j < a; ++j) {
        vector<vector<double>> probs(n, vector<double>(n));
        for (auto& row : probs)
            for (double& x : row) {
                f >> x;
                x = log(max(x, 1e-250));
            }
        if (!f) return 5;
        double base = 0;
        for (int r = 0; r < n; ++r) base += probs[r][r];
        vector<Choice> choices;
        auto consider = [&](initializer_list<int> sites, initializer_list<int> images) {
            int forbidden = (rs[j] - 1 + n) % n;
            int preimage = forbidden;
            double score = base;
            auto image = images.begin();
            for (int site : sites) {
                if (*image == forbidden) preimage = site;
                score += probs[site][*image] - probs[site][site];
                ++image;
            }
            if (lookup[preimage] >= 0) return;
            Choice choice{score, int(choices.size()), id};
            image = images.begin();
            for (int site : sites) choice.row[site] = *image++;
            choices.push_back(std::move(choice));
        };
        consider({}, {});
        if (j)
            for (int x = 0; x < n; ++x)
                for (int y = x+1; y < n; ++y)
                    for (int z = y+1; z < n; ++z) {
                        consider({x,y,z}, {y,z,x});
                        consider({x,y,z}, {z,x,y});
                        for (int t = z+1; t < n; ++t) {
                            consider({x,y,z,t}, {y,x,t,z});
                            consider({x,y,z,t}, {z,t,x,y});
                            consider({x,y,z,t}, {t,z,y,x});
                        }
                    }
        int rank = 0;
        if (!target.empty()) {
            auto ref = find_if(choices.begin(), choices.end(), [&](const Choice& c) {
                return c.row == target[j];
            });
            if (ref == choices.end()) return 6;
            rank = 1 + count_if(choices.begin(), choices.end(), [&](const Choice& c) {
                return better(c, *ref);
            });
        }
        auto top = min<size_t>(128, choices.size());
        partial_sort(choices.begin(), choices.begin()+top, choices.end(), better);
        o << j << ' ' << choices.size() << ' ' << rank << ' ' << top << '\n';
        for (size_t i = 0; i < top; ++i) {
            o << choices[i].score;
            for (int x : choices[i].row) o << ' ' << x;
            o << '\n';
        }
    }
    return o ? 0 : 7;
}

int main(int argc, char** argv) {
    if (argc == 4 && string(argv[1]) == "--round")
        return archived_search_main(argc, argv);
    if ((argc == 4 || argc == 5) && string(argv[1]) == "--rank")
        return rankings(argv[2], argv[3], argc == 5 ? argv[4] : "");
    return 2;
}
