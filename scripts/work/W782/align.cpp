// Scalar best alignment ending anywhere. Each clock carries one mask of
// supported input letters. No path, spelling, or text is reconstructed.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

using U = uint32_t;
using Cost = uint8_t;
using Row = vector<Cost>;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string text;
    int count;
    while (cin >> text >> count) {
        vector<int> source, compact;
        for (char ch: text) {
            int v = ch - 'A';
            assert(v >= 0 && v < 30);
            source.push_back(v);
            if (v != 29) compact.push_back(v);
        }
        while (count--) {
            int n;
            cin >> n;
            assert(n > 0 && n <= 64 && n <= int(text.size()));
            vector<U> legal(n);
            for (auto& m : legal) cin >> m;
            for (int mode = 0; mode < 3; mode++) {
                const auto& x = mode == 2 ? compact : source;
                Row p(x.size()+1), d(x.size()+1);
                for (int t = 0; t < n; t++) {
                    int omit = !(mode == 2 && (legal[t] & (1u << 29)));
                    d[0] = mode ? p[0]+omit : 100;
                    int best = d[0];
                    if (mode == 0) {
                        for (size_t j = 0; j < x.size(); j++)
                            d[j+1] = p[j] + !((legal[t] >> x[j]) & 1);
                    } else {
                        for (size_t j = 0; j < x.size(); j++) {
                            int replace = p[j] + !((legal[t] >> x[j]) & 1);
                            d[j+1] = min(replace, min(d[j]+1, p[j+1]+omit));
                        }
                    }
                    best = *min_element(d.begin(), d.end());
                    assert(best <= t+1);
                    cout << best << ' ';
                    p.swap(d);
                }
            }
            cout << '\n';
            if (double(clock()) / CLOCKS_PER_SEC >= 1500) return 7;
        }
    }
    cerr << double(clock()) / CLOCKS_PER_SEC << '\n';
}
