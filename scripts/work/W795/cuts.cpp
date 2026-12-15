// Anonymous decision with arbitrary monotone copy thresholds. Route A orders thresholds.
// At every clock, all required lower cuts must precede all required upper cuts.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>
#include <set>
#include <numeric>
using namespace std;
namespace{
using I=uint32_t;
using Mask=unsigned __int128;
inline int ix(Mask u){return uint64_t(u)?__builtin_ctzll(u):64+__builtin_ctzll(u>>64);}
inline int sz(Mask u){return __builtin_popcountll(u)+__builtin_popcountll(u>>64);}
struct Bounds{I l=0,h=0;};
struct Order{
    I pre[32]{},post[32]{};
    Bounds need[160]{};
    static I reach(I set,const I *sets){
        I out=0;
        for(;set;set&=set-1)out|=sets[__builtin_ctz(set)];
        return out;
    }
    bool add(I left,I right){
        if(!left || !right)return true;
        I a=reach(left,pre),b=reach(right,post);
        if(a&b)return false;
        for(I x=a;x;x&=x-1)post[__builtin_ctz(x)]|=b;
        for(I x=b;x;x&=x-1)pre[__builtin_ctz(x)]|=a;
        return true;
    }
    bool install(int t,Bounds v){
        Bounds& w=need[t];
        if(!(v.l&~w.l) && !(v.h&~w.h))return true;
        w.l|=v.l;w.h|=v.h;
        return add(w.l,w.h);
    }
};
struct Expired{};
struct Case {
    int n,K,T,half;
    struct Visit{int t,y;};
    using Choices=array<Mask,83>;
    vector<Visit> rows[83];
    vector<int> book;
    Bounds v[82][82];
    Mask lower[82][32]{},upper[82][32]{};
    Order initial;
    double start,budget;
    long long nodes=0,probes=0;
    int depth=0,chosen[83]{};
    double elapsed(){return double(clock()-start)/CLOCKS_PER_SEC;}
    void build(){
        vector<int> freq(n);
        for(int x:book)freq[x]++;
        for(int i=0;i<32;i++)initial.pre[i]=initial.post[i]=I(1)<<i;
        I index[16][16]{};
        int ptr=half&1;
        for(int m:set<int>(freq.begin(),freq.end()))if(m>1){
            assert(m<16);
            for(int j=1;j<m;j++){
                if((half&1) && 2*j==m)index[m][j]=1;
                else{assert(ptr<32);index[m][j]=I(1)<<ptr++;}
                if(j>1)assert(initial.add(index[m][j-1],index[m][j]));
                if((half&1) && 2*j<m)assert(initial.add(index[m][j],1));
                if((half&1) && 2*j>m)assert(initial.add(1,index[m][j]));
            }
        }
        for(int e=0;e<n;e++){
            int c=book[e],m=freq[c],o=0;
            for(int y=0;y<n;y++){
                int a=(e+n-y)%n;
                if(y && book[a]==c)o++;
                I l=index[m][o],h=index[m][o+1];
                v[y][a]={l,h};
                if(l)lower[y][__builtin_ctz(l)]|=Mask(1)<<a;
                if(h)upper[y][__builtin_ctz(h)]|=Mask(1)<<a;
            }
        }
    }
    bool put(Order& q,int g,int a){
        for(auto e:rows[g])if(!q.install(e.t,v[e.y][a]))return false;
        return true;
    }
    bool search(const Order& q,Choices d,int level){
        if((++nodes&31)==0 && elapsed()>=budget)throw Expired{};
        depth=max(depth,level);
        // Predecessors of forced lower cuts are also lower cuts, likewise successors of upper cuts.
        Bounds forced[160];
        for(int t=0;t<T;t++){
            forced[t].l=Order::reach(q.need[t].l,q.pre);
            forced[t].h=Order::reach(q.need[t].h,q.post);
        }
        int g=-1,best=100;
        for(int j=0;j<K;j++)if(d[j]){
            for(auto e:rows[j]){
                auto w=forced[e.t];
                for(I a=w.l;a;a&=a-1)d[j]&=~upper[e.y][__builtin_ctz(a)];
                for(I a=w.h;a;a&=a-1)d[j]&=~lower[e.y][__builtin_ctz(a)];
                if(!d[j])return false;
            }
            int u=sz(d[j]);
            if(u<best || (u==best && rows[j].size()>rows[g].size())){best=u;g=j;}
        }
        if(g<0)return true;
        Mask options=d[g];d[g]=0;
        for(;options;options&=options-1){
            Order more=q;probes++;
            int a=ix(options);
            if(put(more,g,a) && search(more,d,level+1)){chosen[g]=a;return true;}
        }
        return false;
    }
    bool solve(){
        build();
        if(half>1){
            Order q=initial;
            for(int g=0;g<K;g++)if(!put(q,g,chosen[g]))return false;
            return true;
        }
        Choices d{};
        for(int g=0;g<K;g++){
            if(rows[g].empty())continue;
            for(int a=0;a<n;a++){
                Order q=initial;
                if(put(q,g,a))d[g]|=Mask(1)<<a;
            }
            if(!d[g])return false;
        }
        return search(initial,d,0);
    }
};
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    while(true){
        Case c;int num;
        if(!(cin>>c.n>>c.K>>c.T>>num>>c.half>>c.budget))return 0;
        c.start=clock();
        c.book.resize(c.n);for(auto& x:c.book)cin>>x;
        while(num--){int g,y,t;cin>>g>>y>>t;c.rows[g].push_back({t,y});}
        if(c.half>1)for(int j=0;j<c.K;j++)cin>>c.chosen[j];
        string decision;
        try{decision=c.solve()?"yes":"no";}catch(Expired&){decision="cap";}
        cout<<decision<<" "<<c.nodes<<" "<<c.probes<<" "<<c.depth<<" "<<c.elapsed();
        if(decision=="yes")for(int j=0;j<c.K;j++)cout<<" "<<c.chosen[j];
        cout<<endl;
    }
}
