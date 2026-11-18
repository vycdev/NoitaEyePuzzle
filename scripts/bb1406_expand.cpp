// Add legal action rows to the unchanged bank for a synthetic practice puzzle.
#define RP1348_LIBRARY
#include "rp1348_names.cpp"
#include <set>

// Shared with the frozen bank builder.
using Bank=vector<set<vector<int>>>;
vector<int> conj(vector<int> p,int x,int y){
 swap(p[x],p[y]);for(int&v:p){if(v==x)v=y;else if(v==y)v=x;}return p;
}
vector<vector<int>> universe(){
 set<vector<int>>all;vector<int>p(n);iota(p.begin(),p.end(),0);all.insert(p);
 for(int i=0;i<n;++i)for(int j=i+1;j<n;++j)for(int k=j+1;k<n;++k){
  auto q=p;q[i]=j;q[j]=k;q[k]=i;all.insert(q);q[i]=k;q[k]=j;q[j]=i;all.insert(q);
 }
 for(int i=0;i<n;++i)for(int j=i+1;j<n;++j)for(int k=j+1;k<n;++k)for(int l=k+1;l<n;++l){
  auto q=p;swap(q[i],q[j]);swap(q[k],q[l]);all.insert(q);
  q=p;swap(q[i],q[k]);swap(q[j],q[l]);all.insert(q);
  q=p;swap(q[i],q[l]);swap(q[j],q[k]);all.insert(q);
 }
 return {all.begin(),all.end()};
}
void savebank(string path,const Bank&banks){
 ofstream f(path);f<<n<<' '<<a<<'\n';for(auto&bank:banks){f<<bank.size()<<'\n';for(auto&row:bank){for(int v:row)f<<v<<' ';f<<'\n';}}
}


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
