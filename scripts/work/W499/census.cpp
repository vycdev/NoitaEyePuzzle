// Exact K census for the affine W060 alphabet.
// Walk each edition in both directions. Each output clock is encoded once per slope.
// An edge joins equal labels with no intervening occurrence of that label.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <string>
#include <vector>
using namespace std;

constexpr int n=17;
constexpr int gear[n]={7,6,7,5,6,7,6,8,6,10,5,6,5,7,6,5,9};
using Vec=array<int,n>;
struct Recent {
    int a=-100,b=-100,c=-100,d=-100;
    void add(int v) {
        if (v<=d) return;
        d=v;
        if(d>c) swap(d,c);
        if(c>b) swap(c,b);
        if(b>a) swap(b,a);
    }
};
struct Tally {
    long long cases=0, hits=0, rich=0;
    void add(int h,int r) { ++cases; hits+=h; rich+=r; }
    bool operator==(const Tally& other) const {
        return cases==other.cases && hits==other.hits && rich==other.rich;
    }
};
using Hist=array<Tally,18>;
struct Window { double sum=0, rich=0; int valid=0; bool eligible=false; };
using Packet=array<vector<Window>,2>;

array<Hist,2> scan(const vector<int>& text,int slope,bool reverse,Packet &aggregate,
                   const vector<int>& picked,ostream &sample) {
    array<Hist,2> counts{};
    int len=text.size();
    int last[n+1][83], bad[n][n];
    for(auto &row:last) fill(begin(row),end(row),-100);
    for(auto &row:bad) fill(begin(row),end(row),-100);
    Vec dbl, offset{};
    dbl.fill(-100);
    Recent links[n+1];
    // Reverse may start at arbitrary wheel zero. A constant translation has no effect.
    for(int t=0;t<len;++t) {
        int i=reverse?len-1-t:t;
        int plain=text[i], shifted=slope*plain%83;
        int prev=last[n][plain];
        last[n][plain]=t;
        links[n].add(prev);
        Vec back;
        int phase=(reverse?i-1+n:i)%n;
        for(int p=0;p<n;++p) {
            int value=(shifted+offset[p])%83;
            int j=last[p][value];
            last[p][value]=t;
            if(j==t-1) dbl[p]=j;
            links[p].add(j);
            back[p]=j;
            offset[p]=(offset[p]+(reverse?83-gear[phase]:gear[phase]))%83;
            if(++phase==n) phase=0;
        }
        // A disagreement persists precisely while at least one of the
        // two conflicting predecessor links lies wholly within the window.
        for(int p=0;p<n;++p) for(int q=0;q<p;++q) {
            if(back[p]!=back[q])
                bad[p][q]=max(bad[p][q],max(back[p],back[q]));
        }
        for(int side=0;side<2;++side) {
            int w=24+2*side, lo=t-w+1;
            if(lo<0 || links[n].d<lo) continue;
            int idx=reverse?i:lo;
            int k=0,h=0,r=0;
            for(int p=0;p<n;++p) {
                if(dbl[p]>=lo) continue;
                ++k;
                for(int q=0;q<p;++q) {
                    if(dbl[q]<lo && bad[p][q]<lo) {
                        ++h;
                        if(links[p].d>=lo) ++r;
                    }
                }
            }
            counts[side][k].add(h,r);
            if(reverse) continue;
            Window &z=aggregate[side][idx];
            z.eligible=true;
            if(k>=2) {
                int den=k*(k-1)/2;
                z.sum+=double(h)/den;
                z.rich+=double(r)/den;
                ++z.valid;
            }
            if(picked[idx]&(1<<side)) sample<<w<<' '<<idx<<' '<<slope<<' '<<k<<' '<<h<<' '<<r<<'\n';
        }
    }
    return counts;
}

int main(int argc,char **argv) {
    assert(argc==2);
    string prefix=argv[1];
    ifstream input(prefix+".txt");
    vector<int> text;
    int x,w;
    while(input>>x) {assert(0<=x && x<83); text.push_back(x);}
    assert(!text.empty());
    vector<int> picked(text.size());
    ifstream selection(prefix+".pick");
    while(selection>>w>>x) picked.at(x)|=1<<((w-24)/2);
    Packet a;
    for(auto &v:a) v.resize(text.size());
    ofstream samples(prefix+".audit"), hist(prefix+".hist"), totals(prefix+".totals");
    for(int slope=1;slope<83;++slope) {
        auto f=scan(text,slope,false,a,picked,samples);
        auto b=scan(text,slope,true,a,picked,samples);
        assert(f==b);
        for(int side=0;side<2;++side) for(int k=0;k<=17;++k) {
            auto t=f[side][k];
            hist<<24+side*2<<' '<<slope<<' '<<k<<' '<<t.cases<<' '<<t.hits<<' '<<t.rich<<'\n';
        }
    }
    totals<<setprecision(17);
    for(int side=0;side<2;++side) {
        long double rate=0, rich=0;
        int windows=0, empty=0;
        for(auto z:a[side]) if(z.eligible) {
            if(!z.valid) {++empty; continue;}
            rate+=z.sum/z.valid;
            rich+=z.rich/z.valid;
            ++windows;
        }
        totals<<24+side*2<<' '<<windows<<' '<<empty<<' '<<rate/windows<<' '<<rich/windows<<'\n';
    }
}
