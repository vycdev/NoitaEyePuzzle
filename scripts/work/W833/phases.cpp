// Follow-up 2. All that matters is four missing residues in F41.
// A intersects missing masks in panel order. B proves an upper bound
// using four-element subsets and the pigeonhole principle, longest first.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <numeric>
#include <vector>
using namespace std;
using Mask=uint64_t;
constexpr Mask ALL=(Mask(1)<<41)-1;
using Family=array<array<Mask,2>,9>;
using Data=array<vector<int>,9>;

inline bool enough(Mask a){ return __builtin_popcountll(a)>=4; }

struct Search {
    int best=0;
    array<int,9> phase{},witness{};
    array<int,4> row{},win{};
    void visit(const Family& f,Mask left,int p,int count) {
        if(count+9-p<=best) return;
        if(p==9) {
            best=count;
            witness=phase;
            win=row;
            return;
        }
        for(int h=0;h<2;h++){
            Mask next=left&f[p][h];
            if(enough(next)){
                phase[p]=h;
                visit(f,next,p+1,count+1);
            }
        }
        phase[p]=-1;
        visit(f,left,p+1,count);
    }
    void check(const Data& zs) const {
        auto [a,b,c,d]=win;
        bool seen[41]={};
        int nr=0;
        for(int i=0;i<9;i++){
            int h=witness[i];
            if(h<0) continue;
            nr++;
            auto &z=zs[i];
            for(int t=h+3;t<int(z.size());t+=2)
                seen[(a*z[t-1]+b*z[t]+c*z[t-3]+d*z[t-2])%41]=true;
        }
        assert(nr==best && count(seen,seen+41,true)<=37);
    }
};

inline Mask low(Mask x){return x&-x;}
inline bool has(const array<Mask,2>& p,Mask q) {
    return !(q&~p[0]) || !(q&~p[1]);
}

// Can target >= 2 panels be covered? At least two of the first
// (9-target)+2 panels must work. Choose the first two, then every
// quartet jointly missing there. Subsequent choices are independent.
bool quartet(const Family& f,int target){
    if(target==10) return false;
    assert(target>=2 && target<=9);
    int last=10-target;
    for(int j=1;j<=last;j++) for(int i=0;i<j;i++)
    for(Mask u:f[i]) for(Mask v:f[j]){
        Mask left=u&v;
        if(!enough(left)) continue;
        for(Mask a=left;a;a-=low(a))
        for(Mask b=a-low(a);b;b-=low(b))
        for(Mask c=b-low(b);c;c-=low(c))
        for(Mask d=c-low(c);d;d-=low(d)){
            Mask q=low(a)|low(b)|low(c)|low(d);
            int k=2;
            for(int p=j+1;p<9 && k+9-p>=target && k<target;p++)
                k+=has(f[p],q);
            if(k>=target) return true;
        }
    }
    return false;
}

Search solve(const Data& z){
    Search s;
    struct Record {int current[2],prev[2];};
    vector<Record> records;
    array<int,18> stop{};
    for(int p=0;p<9;p++) for(int h=0;h<2;h++){
        auto &v=z[p];
        for(int i=h+2;i+1<int(v.size());i+=2)
            records.push_back({{v[i],v[i+1]},{v[i-2],v[i-1]}});
        stop[2*p+h]=int(records.size());
    }
    int n=int(records.size());
    vector<int> first(n),base(n);
    for(int line=0;line<42;line++){
        int a=line!=41,b=line==41 ? 1:line;
        for(int i=0;i<n;i++) first[i]=a*records[i].current[0]+b*records[i].current[1];
        for(int c=0;c<41;c++){
            for(int i=0;i<n;i++) base[i]=first[i]+c*records[i].prev[0];
            for(int d=0;d<41;d++){
                s.row={a,b,c,d};
                Family f;
                for(int p=0,i=0;p<18;p++){
                    Mask seen=0;
                    for(;i<stop[p];i++)
                        seen|=Mask(1)<<((base[i]+d*records[i].prev[1])%41);
                    f[p/2][p%2]=ALL^seen;
                }
                s.visit(f,ALL,0,0);
                if(s.best==9) return s;
            }
        }
    }
    return s;
}

void bound(const Data& data,int best) {
    if(best==9) return;
    // In the other projective chart construct all adjacent dot products,
    // combining the entry at t with a dot product two clocks earlier.
    vector<int> order{0,1,2,3,4,5,6,7,8};
    stable_sort(order.begin(),order.end(),[&](int a,int b){return data[a].size()>data[b].size();});
    array<int,9> stop{};
    vector<int> x,y;
    for(int p=0;p<9;p++){
        auto &v=data[order[p]];
        for(int i=1;i<int(v.size());i++){
            x.push_back(v[i-1]%41);
            y.push_back(v[i]%41);
        }
        stop[p]=int(x.size());
    }
    int n=int(x.size());
    vector<unsigned char> U(41*n),V(41*n);
    for(int k=0;k<41;k++) for(int i=0;i<n;i++){
        U[k*n+i]=k*x[i]%41;
        V[k*n+i]=k*y[i]%41;
    }
    Mask bit[123];
    for(int i=0;i<123;i++) bit[i]=Mask(1)<<(i%41);
    vector<int> b(n);
    for(int l=0;l<=41;l++) for(int u=0;u<41;u++){
        for(int i=2;i<n;i++) b[i]=(l==41?x[i]:(l*x[i]+y[i])%41)+U[u*n+i-2];
        for(int v=0;v<41;v++){
            Family f;
            for(int p=0,i=0;p<9;p++){
                Mask even=0,odd=0;
                i+=2;
                for(;i+1<stop[p];i+=2){
                    even|=bit[b[i]+V[v*n+i-2]];
                    odd|=bit[b[i+1]+V[v*n+i-1]];
                }
                if(i<stop[p]){
                    even|=bit[b[i]+V[v*n+i-2]];
                    ++i;
                }
                f[p]={ALL^even,ALL^odd};
            }
            assert(!quartet(f,best+1));
        }
    }
}
int main(int argc,char**){
    if(argc>1){
        int n;
        if(scanf("%d",&n)!=1) return 1;
        for(int j=0;j<n;j++){
            Family f;
            for(auto &p:f) for(auto &m:p){
                unsigned long long x;
                if(scanf("%llu",&x)!=1) return 2;
                m=x;
            }
            Search s;
            s.visit(f,ALL,0,0);
            for(int t=2;t<=9;t++) assert(quartet(f,t)==(t<=s.best));
            printf("%d\n",s.best);
        }
        return 0;
    }
    Data zs;
    for(auto &row:zs){
        int n;
        if(scanf("%d",&n)!=1 || n<4) return 3;
        row.resize(n);
        for(auto &x:row) if(scanf("%d",&x)!=1 || x<0 || x>=82) return 4;
    }
    clock_t t=clock();
    auto s=solve(zs);
    clock_t mid=clock();
    s.check(zs);
    bound(zs,s.best);
    clock_t end=clock();
    printf("%d %.8f %.8f\n",s.best,double(mid-t)/CLOCKS_PER_SEC,double(end-mid)/CLOCKS_PER_SEC);
}
