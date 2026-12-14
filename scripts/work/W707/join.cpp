// Alternate raw-label join for W707 triggers. Index the demands from the
// fork, probe by prefix polynomial, and physically replay every complete join.
#include <cstdint>
#include <cassert>
#include <iostream>
#include <vector>
#include <array>
#include <unordered_map>
#include <algorithm>
using namespace std;
using I=int64_t;
struct E { I label, z, bit; };
using Path=vector<E>;
I recip(I x,I p){return x==1?1:p-p/x*recip(p%x,p)%p;}
template<I M> void replay(I prime,I g,I seed,int fs,int f) {
    const I p=M?M:prime;
    I Z[83];
    for(auto &x:Z) { cin>>x; if(f) x=g*x%p; }
    Path rows[2];
    array<int,83> flags{};
    for(auto &row:rows) {
        row.resize(50);
        for(int i=fs;i<50;i++) {
            I x;cin>>x;
            row[i]={x,Z[x],0};
            if(i<49) flags[x]|=i<25?1:i<38?2:4;
        }
    }
    I one=1,bit[83]={};
    vector<I> masks[4];
    // Use independent compact bit positions, visiting the labels in reverse.
    for(int x=82;x>=0;--x) if(flags[x]) {
        bit[x]=one; one*=2;
        masks[flags[x]&3].push_back(bit[x]);
    }
    for(auto &row:rows) for(int i=fs;i<50;++i) row[i].bit=bit[row[i].label];
    auto subsets=[](const vector<I>& bits) {
        vector<I> a={0};
        for(I x:bits) for(int j=int(a.size())-1;j>=0;--j) a.push_back(a[j]|x);
        return a;
    };
    auto late=subsets(masks[0]),pre=subsets(masks[1]),fork=subsets(masks[2]),both=subsets(masks[3]);
    I power[51]={1}, solve[51][51]={};
    for(int k=1;k<=50;k++) power[k]=power[k-1]*g%p;
    for(int k=13;k<=26;k++) for(int j=13;j<=26;j++)
        if(power[k]!=power[j]) solve[k][j]=recip((power[k]+p-power[j])%p,p);
    // Evaluate the constant term from right to left. Hold off modular
    // reduction until each product has been reduced, to avoid overflow.
    auto expr=[&](I table,int w,int lo,int hi) {
        int n=0;
        I sum=0;
        for(int t=hi;t>=lo;--t) {
            E cell=rows[w][t];
            if(table&cell.bit) ++n;
            sum+=power[n]*cell.z%p;
            ++n;
        }
        return make_pair(n,sum%p);
    };
    vector<I> hits(__builtin_popcountll(one-1)+1);
    I same[2][4]={};
    auto verify=[&](I assignment) {
        I a=seed,b=seed;
        int lengths[2]={};
        for(int i=fs;i<50;++i) {
            I x=g*a%p,y=g*b%p;
            if(i>=30 && i<=32) {
                if(lengths[0]==i-30 && (162*x/p+1)/2==(162*y/p+1)/2) lengths[0]++;
                if(lengths[1]==i-30 && (x-y)%82==0) lengths[1]++;
            }
            if(i>=38) assert(x==y);
            a=(x+rows[0][i].z)%p; b=(y+rows[1][i].z)%p;
            if(!a || !b) return;
            if(assignment&rows[0][i].bit) a=g*a%p;
            if(assignment&rows[1][i].bit) b=g*b%p;
        }
        hits[__builtin_popcountll(assignment)]++;
        for(int k=0;k<2;k++) for(int j=0;j<=lengths[k];j++) same[k][j]++;
    };
    for(I common:both) {
        unordered_multimap<I,I> need;
        need.reserve(fork.size());
        vector<I> all;
        for(I z:fork) {
            auto [i,x]=expr(common|z,0,25,37);
            auto [j,y]=expr(common|z,1,25,37);
            if(power[i]==power[j]) {
                if(x==y) all.push_back(z);
            } else {
                I s=(p+y-x)*solve[i][j]%p;
                if(s) need.emplace(s,z);
            }
        }
        for(I z:pre) {
            auto [i,x]=expr(common|z,0,fs,24);
            I s=(power[i]*seed+x)%p;
            if(!s) continue;
            auto [l,r]=need.equal_range(s);
            for(;l!=r;++l) for(I tail:late) verify(common|z|l->second|tail);
            for(I choice:all) for(I tail:late) verify(common|z|choice|tail);
        }
    }
    for(auto &row:same) for(auto n:row) cout<<n<<' ';
    for(I v:hits) cout<<v<<' ';
    cout<<'\n';
}
int main() {
    I p,g,s;
    int fs,f;
    while(cin>>p>>g>>s>>fs>>f) {
        if(p==2147483647) replay<2147483647>(p,g,s,fs,f);
        else replay<0>(p,g,s,fs,f);
    }
}
