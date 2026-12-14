// stdin: one matrix per job; each entry a list of translated observed residues.
#include <algorithm>
#include <bitset>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Mask = bitset<83>;
using Wide = unsigned __int128;
int bits(Wide m) {
    return __builtin_popcountll(m)+__builtin_popcountll(m>>64);
}
int main() {
    int n;
    while (cin>>n) {
        vector<vector<Mask>> a(n,vector<Mask>(n));
        vector<vector<Wide>> b(n,vector<Wide>(n));
        for (int i=0;i<n;++i) for (int j=0;j<n;++j) {
            unsigned long long hi,lo;
            cin>>hi>>lo;
            a[i][j]=(Mask(hi)<<64)|Mask(lo);
            b[i][j]=((Wide)hi<<64)|lo;
        }
        int one=0,two=0,three=0;
        for (int i=0;i<n;++i) {
            int m=83;
            for (auto s:a[i]) m=min(m,(int)s.count());
            one=max(one,m);
            for (int j=0;j<i;++j) {
                int p=83;
                for (int x=0;x<n;++x) for (int y=0;y<n;++y) if (x!=y)
                    p=min(p,(int)(a[i][x]|a[j][y]).count());
                two=max(two,p);
            }
            if (i%3==2) {
                int q=83;
                for (int x=0;x<n;++x) for (int y=0;y<n;++y) if (x!=y)
                    for (int z=0;z<n;++z) if (x!=z && y!=z)
                        q=min(q,(int)(a[i][x]|a[i-1][y]|a[i-2][z]).count());
                three=max(three,q);
            }
        }
        // Independent threshold decision via simultaneous absence (De Morgan).
        Wide all=((Wide)1<<83)-1;
        for (int size=1;size<=3;++size) {
            int absent=83;
            for (int i=0;i<n;++i) {
                if (size==3 && (i%3 || i+2>=n)) continue;
                for (int j=(size==2?i+1:i+size-1);j<(size==2?n:i+size);++j) {
                    int most=0;
                    for (int x=0;x<n;++x) {
                        auto left=all^b[i][x];
                        if (size==1) {most=max(most,bits(left)); continue;}
                        for (int y=0;y<n;++y) if (y!=x) {
                            auto ends=left&~b[j][y];
                            if (size==2) most=max(most,bits(ends));
                            else for (int z=0;z<n;++z) if (z!=x && z!=y)
                                most=max(most,bits(ends&~b[i+1][z]));
                        }
                    }
                    absent=min(absent,most);
                }
            }
            assert(83-absent==(size==1?one:size==2?two:three));
        }
        cout<<one<<' '<<two<<' '<<three<<'\n';
    }
}
