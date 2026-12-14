// Longest compatible run from each payload position by two suffix recurrences.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

using U = uint8_t;
using Row = vector<U>;

void lengths(const string& text, const vector<Row>& allowed, bool optional, Row& best) {
    int n = int(best.size());
    Row next(n+1), cur(n+1);
    if (optional) {
        for (int i = n-1; i >= 0; --i) {
            if (allowed[29][i]) next[i] = next[i+1]+1;
            best[i] = max(best[i], next[i]);
        }
    }
    for (auto it = text.rbegin(); it != text.rend(); ++it) {
        int letter = *it-'A';
        if (optional && letter == 29) continue;
        const U* ok = allowed[letter].data();
        if (optional) {
            for (int i = n-1; i >= 0; --i) {
                int a = ok[i] ? 1 + next[i+1] : 0;
                int b = allowed[29][i] ? 1 + cur[i+1] : 0;
                cur[i] = max(a,b);
                best[i] = max(best[i],cur[i]);
            }
        } else {
            for (int i = 0; i < n; ++i) {
                cur[i] = ok[i] ? 1 + next[i+1] : 0;
                best[i] = max(best[i],cur[i]);
            }
        }
        next.swap(cur);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string text;
    int count;
    while (cin >> text >> count) {
        string back(text.rbegin(), text.rend());
        while (count--) {
            int n;
            cin >> n;
            assert(n > 0 && n < 255);
            vector<Row> legal(30,Row(n));
            for (int i=0;i<n;++i) {
                uint32_t m;
                cin >> m;
                for (int j=0; j<30; ++j) legal[j][i] = (m>>j)&1;
            }
            Row best(n), optional(n);
            lengths(text, legal, false, best);
            for (auto x: best) cout << int(x) << ' ';
            lengths(back, legal, false, best);
            for (auto x: best) cout << int(x) << ' ';
            lengths(text, legal, true, optional);
            lengths(back, legal, true, optional);
            for (auto x: optional) cout << int(x) << ' ';
            cout << '\n';
            if (double(clock()) / CLOCKS_PER_SEC >= 1500) return 7;
        }
    }
    cerr << double(clock()) / CLOCKS_PER_SEC << '\n';
}
