// Anonymous decision with arbitrary monotone copy thresholds. Route B orders clocks.
// For each m, all clocks taking a lower ordinal precede every clock taking a higher one.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <cstdint>
#include <vector>
#include <iostream>
using namespace std;
namespace{
struct Set{
    uint64_t word[3]{};
    bool has(int t)const{return (word[t>>6]>>(t&63))&1;}
    void insert(int t){word[t>>6]|=uint64_t(1)<<(t&63);}
    bool meet(const Set& x)const{return ((word[0]&x.word[0])|(word[1]&x.word[1])|(word[2]&x.word[2]))!=0;}
    void join(const Set& x){for(int i=0;i<3;i++)word[i]|=x.word[i];}
    template<class F> void each(F f)const{
        for(int i=0;i<3;i++)for(auto z=word[i];z;z&=z-1)f(i*64+__builtin_ctzll(z));
    }
};
struct Pick{int m,o;};
#ifdef TIGHTEN
// Record implied ordinal ranges at every clock. Bit (m,j) means reaching the j-th copy threshold.
using Range=uint32_t;
Range lt[14][14],ge[14][14];
#endif
struct State{
#ifdef TIGHTEN
    Range low[160]{},high[160]{};
#endif
    Set earlier[160],later[160],used[14][14];
    uint8_t known[160][14]{}; // ordinal + 1
    bool add(int t,int m,int o){
        if(known[t][m])return known[t][m]==o+1;
#ifdef TIGHTEN
        if((low[t]&lt[m][o]) || (high[t]&ge[m][o]))return false;
#endif
        Set a,b;
        for(int i=0;i<o;i++)a.join(used[m][i]);
        for(int i=o+1;i<m;i++)b.join(used[m][i]);
        // Each added edge is incident on t. Expand by old reachability first.
        if(a.meet(later[t]) || b.meet(earlier[t]))return false;
        Set p=earlier[t],q=later[t];
        p.join(a);q.join(b);
        a.each([&](int j){p.join(earlier[j]);});
        b.each([&](int j){q.join(later[j]);});
        if(p.meet(q))return false;
#ifdef TIGHTEN
        // Every earlier clock has ordinal <= that at t for each size. The reverse holds later.
        Range l=low[t]|ge[m][o],h=high[t]|lt[m][o];
        a.each([&](int j){l|=low[j];});
        b.each([&](int j){h|=high[j];});
        if(l&h)return false;
        low[t]=l;high[t]=h;
        p.each([&](int j){high[j]|=h;});
        q.each([&](int j){low[j]|=l;});
#endif
        p.each([&](int j){later[j].join(q);later[j].insert(t);});
        q.each([&](int j){earlier[j].join(p);earlier[j].insert(t);});
        earlier[t]=p;later[t]=q;
        known[t][m]=o+1;
        used[m][o].insert(t);
        return true;
    }
};
struct Cap{};
struct Job {
    int n,k,T,half;
    double start,limit;
    long long nodes=0,probes=0;
    int depth=0,choice[83]{};
    vector<int> book;
    vector<pair<int,int>> visit[83];
    Pick need[82][82];
    // Masks of turns taking the specified ordinal for each size and rank.
    using Mask=unsigned __int128;
#ifdef TIGHTEN
    Mask zero[82][32]{},one[82][32]{};
#else
    Mask take[82][14][14]{};
#endif
    using Choices=array<Mask,83>;
    double elapsed(){return double(clock()-start)/CLOCKS_PER_SEC;}
    bool add(State& st,int row,int turn){
        for(auto [t,y]:visit[row]){
            auto [m,o]=need[turn][y];
            if(m==1)continue;
            if(!st.add(t,m,o))return false;
            if((half&1) && 2*o+1!=m && !st.add(t,2,2*o+1>m))return false;
        }
        return true;
    }
    bool go(const State& st,Choices d,int level){
        if((++nodes&31)==0 && elapsed()>=limit)throw Cap{};
        depth=max(depth,level);
        int row=-1,small=100;
#ifdef ASCENDING
        for(int j=0;j<k;j++)if(d[j]){
#else
        for(int j=k-1;j>=0;j--)if(d[j]){
#endif
            for(auto [t,y]:visit[j]){
#ifdef TIGHTEN
                for(Range z=st.low[t];z;z&=z-1)d[j]&=~zero[y][__builtin_ctz(z)];
                for(Range z=st.high[t];z;z&=z-1)d[j]&=~one[y][__builtin_ctz(z)];
#else
                for(int m=2;m<=10;m++)if(st.known[t][m]){
                    int o=st.known[t][m]-1;
                    d[j]&=~(take[y][m][m]^take[y][m][o]);
                }
#endif
                if(!d[j])return false;
            }
            int q=__builtin_popcountll(d[j])+__builtin_popcountll(d[j]>>64);
            if(q<small || (q==small && visit[j].size()>visit[row].size())){row=j;small=q;}
        }
        if(row==-1)return true;
        Mask opts=d[row];d[row]=0;
        while(opts){
#ifdef ASCENDING
            int a=uint64_t(opts)?__builtin_ctzll(opts):64+__builtin_ctzll(opts>>64);
#else
            int a=opts>>64?127-__builtin_clzll(opts>>64):63-__builtin_clzll(opts);
#endif
            opts^=Mask(1)<<a;
            State next=st;probes++;
            if(add(next,row,a) && go(next,d,level+1)){choice[row]=a;return true;}
        }
        return false;
    }
    bool run(){
#ifdef TIGHTEN
        int freq[83]={};for(int c:book)freq[c]++;
        int shift[14]={},offset=0;
        for(int m=2;m<=10;m++)if(count(freq,freq+83,m) || m==2){
            shift[m]=offset;offset+=m-1;
            assert(offset<32);
            for(int o=0;o<m;o++){
                ge[m][o]=((Range(1)<<o)-1)<<shift[m];
                lt[m][o]=((Range(1)<<(m-1))-1-((Range(1)<<o)-1))<<shift[m];
            }
        }
#endif
        auto r=book;
        for(int a=0;a<n;a++){
            vector<vector<int>> lists(n);
            for(int j=0;j<n;j++)lists[r[j]].push_back(j);
            for(auto& ranks:lists){
                int m=ranks.size();assert(m<=10);
                for(int o=0;o<m;o++){
                    int y=ranks[o];
                    need[a][y]={m,o};
#ifdef TIGHTEN
                    if(o>0)one[y][shift[m]+o-1]|=Mask(1)<<a;
                    if(o+1<m)zero[y][shift[m]+o]|=Mask(1)<<a;
                    if((half&1) && 2*o+1<m)zero[y][shift[2]]|=Mask(1)<<a;
                    if((half&1) && 2*o+1>m)one[y][shift[2]]|=Mask(1)<<a;
#else
                    take[y][m][m]|=Mask(1)<<a;
                    take[y][m][o]|=Mask(1)<<a;
                    if((half&1) && 2*o+1!=m){
                        take[y][2][2]|=Mask(1)<<a;
                        take[y][2][2*o+1>m]|=Mask(1)<<a;
                    }
#endif
                }
            }
            rotate(r.begin(),r.begin()+1,r.end());
        }
        if(half>1){
            State s{};
            for(int j=0;j<k;j++)if(!add(s,j,choice[j]))return false;
            return true;
        }
        Choices d{};
        for(int j=0;j<k;j++){
            if(visit[j].empty())continue;
            for(int a=0;a<n;a++){
                State blank{};
                if(add(blank,j,a))d[j]|=Mask(1)<<a;
            }
            if(!d[j])return false;
        }
        return go(State{},d,0);
    }
};
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    while(true){
        Job z;int m;
        if(!(cin>>z.n>>z.k>>z.T>>m>>z.half>>z.limit))return 0;
        z.start=clock();
        z.book.resize(z.n);for(auto& x:z.book)cin>>x;
        while(m--){int g,y,t;cin>>g>>y>>t;z.visit[g].emplace_back(t,y);}
        if(z.half>1)for(int j=0;j<z.k;j++)cin>>z.choice[j];
        string code;
        try{code=z.run()?"yes":"no";}catch(Cap&){code="cap";}
        cout<<code<<" "<<z.nodes<<" "<<z.probes<<" "<<z.depth<<" "<<z.elapsed();
        if(code=="yes")for(int j=0;j<z.k;j++)cout<<" "<<z.choice[j];
        cout<<endl;
    }
}
