// Compute only bounds. Each job is a list of observed column residues.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Line = array<int,83>;
using Table = vector<Line>;
constexpr int INF = 1000000;

int pairs_bound(const Table &paircost, int period, int n, int m, int offset,
                int stride, int step) {
    if (n<2) return 0;
    int total=0;
    for (int i=0;i<n;++i) for (int j=0;j<i;++j) {
        Line sums{};
        for (int k=0;k<m;++k) {
            int a=(offset+i*stride+k*step)%period;
            int b=(offset+j*stride+k*step)%period;
            auto &p=paircost[a*period+b];
            for (int r=1;r<83;++r) sums[r]+=p[r];
        }
        total+=*min_element(sums.begin()+1,sums.end());
    }
    return (total+n-2)/(n-1);
}

int main() {
    int w,h,n;
    Line inv{};
    for (int x=1;x<83;++x)
        for (int y=1;y<83;++y) if ((x*y)%83==1) inv[x]=y;
    while (cin>>w>>h>>n) {
        int p=w*h;
        Line good{};
        int count;
        cin>>count;
        while (count--) {int x; cin>>x; good[x]=1;}
        Table costs(p), alt(p);
        for (int i=0;i<n;++i) {
            int tick,d;
            cin>>tick>>d;
            for (int k=1;k<83;++k) costs[tick%p][k]+=1-good[(d+83-k)%83];
            // Recount from possible source letters, decrementing the default charge.
            auto &line=alt[tick%p];
            for (int &v:line) ++v;
            for (int x=0;x<83;++x) if (good[x]) --line[(d-x+83)%83];
        }
        int independent=0;
        for (int i=0;i<p;++i) {
            assert(equal(costs[i].begin()+1,costs[i].end(),alt[i].begin()+1));
            independent+=*min_element(costs[i].begin()+1,costs[i].end());
        }
        Table pairs(p*p);
        for (int i=0;i<p;++i) for (int j=0;j<i;++j) {
            Line &v=pairs[i*p+j], &back=pairs[j*p+i];
            v.fill(INF);
            back.fill(INF);
            for (int x=1;x<83;++x) for (int y=1;y<83;++y) {
                int r=(inv[x]*y)%83;
                v[r]=min(v[r],costs[i][x]+costs[j][y]);
            }
            // Independent enumeration via repeated modular addition.
            for (int r=1;r<83;++r) {
                int z=r;
                for (int x=1;x<83;++x) {
                    back[r]=min(back[r],alt[j][x]+alt[i][z]);
                    z+=r;
                    if (z>=83) z-=83;
                }
                assert(back[r]==v[inv[r]]);
            }
        }
        cout<<independent;
        // A whole row rotation just renames the slow factor.
        for (int phase=0;phase<w;++phase) {
            int offset=p-phase;
            int rows=pairs_bound(pairs,p,h,w,offset,w,1);
            int cols=pairs_bound(pairs,p,w,h,offset,1,w);
            // Recount by scattering tick pairs into unordered axis pairs.
            for (bool trans:{false,true}) {
                int size=trans?w:h;
                Table scatter(size*size);
                for (int a=0;a<p;++a) for (int b=a+1;b<p;++b) {
                    int i=(a+phase)%p,j=(b+phase)%p;
                    if (trans ? i/w!=j/w : i%w!=j%w) continue;
                    int u=trans?i%w:i/w, v=trans?j%w:j/w;
                    auto &s=scatter[min(u,v)*size+max(u,v)];
                    auto &q=pairs[a*p+b];
                    for (int r=1;r<83;++r) s[r]+=q[u<v?r:inv[r]];
                }
                int charge=0;
                for (auto &s:scatter) charge+=*min_element(s.begin()+1,s.end());
                assert((size==1?0:(charge+size-2)/(size-1))==(trans?cols:rows));
            }
            cout<<' '<<rows<<' '<<cols;
        }
        cout<<endl;
    }
}
