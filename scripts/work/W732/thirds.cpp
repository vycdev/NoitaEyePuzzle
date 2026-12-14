// Wrap-around pools. Each live arc meeting all three sectors must
// have its own pool. This scan packs blocks differently from orbit.cpp.
#include "ordinal.hpp"
#include <ctime>
#include <string>
using namespace std;

using Bits=U __attribute__((vector_size(32)));
struct Flag { Bits a,b,c; };
struct Work {
    string name;
    Rows ts;
    U hist[83]{}, weak[83]{};
};

bool alternate(List x,List y,bool reverse){
    if(x.empty() || y.empty()) return false;
    sort(x.begin(),x.end());
    if(!reverse){
        // All y must use one circular gap in x.
        int last=-1;
        for(int s:y){
            auto pos=lower_bound(x.begin(),x.end(),s);
            if(pos!=x.end() && *pos==s) return true;
            int k=(pos-x.begin())%x.size();
            if(last!=-1 && k!=last) return true;
            last=k;
        }
        return false;
    }
    sort(y.begin(),y.end());
    size_t i=0,j=0;
    int prev=-1,runs=0;
    while(i<x.size() && j<y.size()){
        if(x[i]==y[j]) return true;
        int which=x[i]>y[j];
        if(which) ++j; else ++i;
        runs+=which!=prev;
        prev=which;
    }
    return runs+1>=4;
}

int clique(const Rows& draws,bool reverse){
    int n=draws.size();
    List degree(n);
    Rows graph(n);
    int left=n;
    for(int i=0;i<n;++i){
        if(draws[i].empty()){
            degree[i]=-1; --left; continue;
        }
        for(int j=0;j<i;++j){
            if(draws[j].empty() || alternate(draws[i],draws[j],reverse)) continue;
            graph[i].push_back(j); graph[j].push_back(i);
            ++degree[i]; ++degree[j];
        }
    }
    for(;;){
        int u=max_element(degree.begin(),degree.end())-degree.begin();
        if(degree[u]<=0) break;
        --left;
        degree[u]=-1;
        for(int j:graph[u]) if(degree[j]>0) --degree[j];
    }
    return left;
}

template<bool Rev>
void block(Work &z,const vector<Flag>& flags,const vector<int>& tape,int cutoff,int n){
    Bits c[7]{};
    for(auto &row:z.ts){
        Bits x{},y{},u{};
        if constexpr(Rev){
            // Reverse flags encode missing each sector. Accumulate
            // an intersection for each absent color.
            x=y=u=~Bits{};
            for(auto j=row.rbegin();j!=row.rend();++j){
                x&=flags[*j].a; y&=flags[*j].b; u&=flags[*j].c;
            }
        }else{
            for(int t:row){
                x|=flags[t].a; y|=flags[t].b; u|=flags[t].c;
            }
        }
        Bits carry=Rev ? ~(x|y|u) : x&y&u;
        for(auto &plane:c){
            auto both=carry&plane;
            plane^=carry;
            carry=both;
        }
    }
    for(int w=0;w<4;++w){
        U a[8]={};
        for(int j=0;j<7;++j) a[j]=c[j][w];
        // Swap rows and columns of every 8x8 bit submatrix.
        U mask=0x0f0f0f0f0f0f0f0fULL;
        for(int k=4;k;k>>=1){
            for(int r=0;r<8;++r) if(!(r&k)){
                U d=((a[r]>>k)^a[r+k])&mask;
                a[r]^=d<<k;
                a[r+k]^=d;
            }
            mask^=mask<<(k/2);
        }
        for(int j=0;j<8;++j) for(int r=0;r<8;++r){
            int index=64*w+8*j+r;
            if(index>=n) return;
            int v=(a[r]>>(j*8))&255;
            assert(v<=int(z.ts.size()));
            ++z.hist[v];
            if(v<=cutoff){
                Rows draws(z.ts.size());
                for(int i=0;i<int(z.ts.size());++i)
                    for(int t:z.ts[i]) draws[i].push_back(tape[index+t]);
                int best=clique(draws,Rev);
                ++z.weak[max(v,best)];
            }
        }
    }
}

template<bool Rev>
int run(){
    int p,g,inv,limit,ranks,cut,jobs;
    U first;
    cin>>p>>g>>inv>>first>>limit>>ranks>>cut>>jobs;
    assert(U(g)*inv%p==1);
    vector<Work> batch(jobs);
    int length=1;
    for(auto &z:batch){
        cin>>z.name;
        z.ts=read_rows(ranks);
        for(auto &r:z.ts) for(int t:r) length=max(length,t+1);
    }
    // A circular buffer is unnecessary. Keep a window of length 256+span.
    // Forward: pad on right. Reverse: advance the window in reverse by
    // 256 places but store cells in chronological order.
    vector<Flag> flags(length);
    int padded=(length+256+63)/64*64;
    vector<int> tape(padded);
    vector<U> a(padded/64+1), b(a.size()), c(a.size());
    U current=first, sum=0;
    if(Rev) for(int k=1;k<256;k++) current=current*inv%p;
    for(int pos=0;pos<limit;){
        if(pos%1048576==0 && double(clock())/CLOCKS_PER_SEC>=1495) return 7;
        int n=min(256,limit-pos);
        if(Rev && n<256) for(int i=n;i<256;++i) current=current*g%p;
        if constexpr(Rev){
            U s=current;
            for(int k=1;k<padded;k++) s=s*g%p;
            for(int k=padded-1;k>=0;k--){
                tape[k]=s;
                s=s*inv%p;
                if(k==0) assert(current==U(tape[0]));
            }
            current=s;
            if(pos+n<limit) for(int k=1;k<256;k++) current=current*inv%p;
        }else{
            U s=current;
            for(int &v:tape){v=s; s=s*g%p;}
            current=tape[n];
        }
        for(int k=0;k<n;++k) sum+=tape[k];
        for(int i=0;i<padded/64;i++){
            U x=0,y=0,z=0;
            for(int j=63;j>=0;--j){
                U s=tape[i*64+j];
                if constexpr(Rev){
                    U left=p/3, right=2*U(p)/3;
                    x=x*2+(s>left);
                    y=y*2+((s<=left)|(s>right));
                    z=z*2+(s<=right);
                }else{
                    U sector=3*s/p;
                    x|=U(sector==0)<<j;
                    y|=U(sector==1)<<j;
                    z|=U(sector==2)<<j;
                }
            }
            a[i]=x; b[i]=y; c[i]=z;
        }
        for(int t=0;t<length;t++){
            auto get=[&](const vector<U>& v){
                Bits u{};
                for(int i=0;i<4;i++){
                    int k=i+t/64;
                    u[i]=U((__uint128_t(v[k+1])<<64|v[k])>>(t%64));
                }
                return u;
            };
            flags[t]={get(a),get(b),get(c)};
        }
        for(auto &z:batch) block<Rev>(z,flags,tape,cut,n);
        pos+=n;
        if(pos%536870912==0) cerr<<"thirds "<<Rev<<" "<<pos<<" cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
    if(limit==p-1) assert(current==first && sum==U(p)*(p-1)/2);
    cout<<limit<<' '<<sum<<' '<<double(clock())/CLOCKS_PER_SEC<<'\n';
    for(auto &z:batch){
        cout<<z.name;
        for(int v=0;v<=ranks;v++) cout<<' '<<z.hist[v];
        for(int v=0;v<=ranks;v++) cout<<' '<<z.weak[v];
        cout<<'\n';
    }
    return 0;
}
int main(int argc,char **argv){
    ios::sync_with_stdio(false);
    assert(argc==2);
    return string(argv[1])=="forward" ? run<false>() : run<true>();
}
