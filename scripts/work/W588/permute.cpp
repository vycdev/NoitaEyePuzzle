// Distinct multiset permutations satisfying same-rank implications.
// Input per line: word count, words, then one encoded rank window.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using ID = uint64_t;

struct Search {
    int m, n;
    string words[12], x;
    int prev[64], last[64], lengths[12], skip[12];
    char placed[64];
    vector<ID> f, b;

    void forward(int pos, int mask, ID path) {
        if (!mask) {f.push_back(path); return;}
        unsigned options = mask;
        while(options) {
            int k = __builtin_ctz(options);
            options &= options-1;
            if (mask & skip[k]) continue;
            const char *w = words[k].data();
            int j=pos, end=pos+lengths[k];
            for (;j<end;j++) {
                placed[j]=w[j-pos];
                if (prev[j]>=0 && placed[prev[j]]!=placed[j]) break;
            }
            if (j==end) forward(end,mask^(1<<k),(path<<4)|k);
        }
    }

    // Work from right to left. Compare every copy to the RIGHTMOST
    // occurrence instead of its immediate neighbor. For duplicate words
    // consume the higher numbered copy first in reverse.
    void backward(int end, int mask, ID path, int shift) {
        if (!mask) {b.push_back(path); return;}
        for (int k=m-1;k>=0;k--) {
            if (!(mask&(1<<k)) || (k+1<m && (mask&(2<<k)) && words[k]==words[k+1])) continue;
            int start=end-lengths[k], j=end;
            while (j>start) {
                --j;
                placed[j]=words[k][j-start];
                if (placed[j]!=placed[last[j]]) break;
                if (j==start) backward(start,mask^(1<<k),path|(ID(k)<<shift),shift+4);
            }
        }
    }

    void run() {
        n=0;
        for(int k=0;k<m;k++){
            cin >> words[k];
            lengths[k]=words[k].size();
            n+=lengths[k];
            skip[k]=(k && words[k-1]==words[k]) ? (1<<(k-1)):0;
        }
        cin >> x;
        assert(n<64 && n==int(x.size()) && m<=12);
        for(int i=0;i<n;i++) {
            prev[i]=-1;
            for(int j=0;j<i;j++) if(x[i]==x[j]) prev[i]=j;
            last[i]=x.rfind(x[i]);
        }
        forward(0,(1<<m)-1,0);
        backward(n,(1<<m)-1,0,0);
        sort(b.begin(),b.end());
        assert(b==f);
        cout<<f.size();
        for(auto path:f) cout<<' '<<path;
        cout<<'\n';
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    for (;;) {
        Search s;
        if(!(cin>>s.m)) break;
        s.run();
    }
}
