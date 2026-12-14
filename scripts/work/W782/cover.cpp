// Union support masks across all frames and tables, then a subset transform.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string text;
    int width, cells, trailing;
    while (cin >> text >> width >> cells >> trailing) {
        assert(width > 0 && width <= 22);
        int size = 1 << width;
        vector<uint8_t> v(size,0);
        for (int c=0;c<cells;++c) {
            int shift;
            cin >> shift;
            vector<uint32_t> accept(width);
            for (auto& m : accept) cin >> m;
            assert(shift+width <= trailing);
            for (int j=0; j<=int(text.size())-trailing; ++j) {
                unsigned int mask = 0;
                for (int i=0;i<width;++i)
                    mask |= ((accept[i] >> (text[j+shift+i]-'A')) & 1u) << i;
                v[mask] = 1;
            }
        }
        cout.write(reinterpret_cast<const char*>(v.data()),size);
        for (int d=1;d<size;d*=2)
            for (int j=0;j<size;j+=2*d)
                for (int i=j;i<j+d;++i)
                    v[i] |= v[i+d];
        int k = width+1, mask = -1, ties = 0;
        for (int m=0;m<size;++m) if (!v[m]) {
            int n = __builtin_popcount(m);
            if (n<k) {
                k=n;
                mask=m;
                ties=1;
            } else if (n==k) ++ties;
        }
        cout << k << ' ' << mask << ' ' << ties << '\n';
        if (double(clock()) / CLOCKS_PER_SEC >= 1500) return 7;
    }
    cerr << double(clock()) / CLOCKS_PER_SEC << '\n';
}
