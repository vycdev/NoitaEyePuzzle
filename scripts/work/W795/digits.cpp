// Completely arbitrary common digit for each (clock, multiplicity).
// Separate implementations of pair supports and assignments to clock/size cells.
#include <algorithm>
#include <array>
#include <cmath>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
namespace{
using Bits=unsigned __int128;
using Domain=array<Bits,83>;
int ix(Bits x){return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
int count1(Bits x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Cap{};
struct Problem {
    int n,k,T;
    vector<int> book;
    vector<array<int,3>> events;
    int a[83]{};
    double start,limit;
    long long nodes=0,probes=0;
    int depth=0;
    double elapsed(){return double(clock()-start)/CLOCKS_PER_SEC;}
    void enter(int level){
        nodes++;
        depth=max(depth,level);
        if((nodes&511)==0 && elapsed()>limit)throw Cap{};
    }
};
#ifdef GUIDE
bool prefer;
#include "guide.hpp"
#endif
struct Pairwise{
#ifdef GUIDE
    Guide guide;
#endif
    Problem& p;
    struct Edge{int other;Domain ok;};
    vector<Edge> adj[83];
    int freq[83]{};
    explicit Pairwise(Problem& ref):p(ref){}
    bool solve(Domain d){
        // Array of sizes, ordinals from backward circular distances.
        int m[82][82],o[82][82];
        Bits by[82][11][11]={};
        for(int e=0;e<p.n;e++){
            int length=count(p.book.begin(),p.book.end(),p.book[e]),q=0;
            assert(length<=10);
            for(int y=0;y<p.n;y++){
                int a=(e+p.n-y)%p.n;
                if(y && p.book[a]==p.book[e])q++;
                m[y][a]=length;o[y][a]=q;
                by[y][length][length]|=Bits(1)<<a;
                by[y][length][q]|=Bits(1)<<a;
            }
        }
        int edge[83][83];for(auto& r:edge)fill(r,r+83,-1);
        for(auto [g,y,t]:p.events)for(auto [h,z,s]:p.events)if(s==t && (g!=h || y<z)){
            if(g==h){
                for(int a=0;a<p.n;a++)if(m[y][a]==m[z][a] && o[y][a]!=o[z][a])d[g]&=~(Bits(1)<<a);
                if(!d[g])return false;
                continue;
            }
            if(edge[g][h]<0){
                edge[g][h]=int(adj[g].size());
                adj[g].push_back({h,{}});adj[g].back().ok.fill((Bits(1)<<p.n)-1);
            }
            freq[g]++;
            Domain& allowed=adj[g][edge[g][h]].ok;
            for(int a=0;a<p.n;a++){
                int l=m[y][a];
                allowed[a]&=~(by[z][l][l]^by[z][l][o[y][a]]);
            }
        }
#ifdef GUIDE
        guide.init(p,d,m,o);
#endif
        return search(d,(Bits(1)<<p.k)-1,0);
    }
    bool search(Domain& d,Bits todo,int level){
        p.enter(level);
        while(todo){
            int g=ix(todo);todo&=todo-1;
            for(auto& e:adj[g]){
                Bits v=0,prev=d[e.other];
                for(Bits b=d[g];b;b&=b-1){
                    v|=e.ok[ix(b)];
                    if((v&prev)==prev)break;
                }
                if(!(v&prev))return false;
                if((prev&v)!=prev){
                    d[e.other]&=v;
                    if(count1(d[e.other])<=5)todo|=Bits(1)<<e.other;
                }
            }
        }
        int g=-1,r=100;
#ifdef GUIDE
        int priority=0;
#endif
        for(int j=0;j<p.k;j++){
            int u=count1(d[j]);
#ifdef GUIDE
            if(u>1 && level<40){
                int rank=guide.first(j,d[j]);
                if(rank<priority)continue;
                if(rank>priority){g=j;r=u;priority=rank;continue;}
            }
#endif
            if(u>1 && (u<r || (u==r && freq[j]>freq[g]))){r=u;g=j;}
        }
        if(g<0){
            for(int j=0;j<p.k;j++)p.a[j]=ix(d[j]);
            return true;
        }
        // Try choices which leave the largest relative domains on neighboring rows.
        pair<int,int> order[82];int used=0;
        for(Bits b=d[g];b;b&=b-1){
            int a=ix(b),loss=0;
            for(auto& e:adj[g]){
                Bits old=d[e.other],gone=old&~e.ok[a];
                if(gone==old){loss=-1;break;}
                if(gone)loss+=100*count1(gone)/count1(old);
            }
#ifdef GUIDE
            if(loss>=0)loss+=guide.loss(g,a);
#endif
            if(loss>=0)order[used++]={loss,a};
        }
        sort(order,order+used);
        for(int j=0;j<used;j++){
            Domain child=d;p.probes++;
            child[g]=Bits(1)<<order[j].second;
            if(search(child,Bits(1)<<g,level+1))return true;
        }
        return false;
    }
};
struct Forward {
    Problem& p;
    using Tape=array<array<signed char,11>,160>;
    struct Event{int row,rank,t;};
    struct Digit{int m,o;};
    vector<Event> rows[83],clocks[160];
    Digit digit[82][82];
    Bits bad[82][11][11]={};
    int fail[83]={};
    explicit Forward(Problem& ref):p(ref){}
    bool solve(Domain d){
        for(int a=0;a<p.n;a++){
            vector<vector<int>> list(p.n);
            for(int y=0;y<p.n;y++)list[p.book[(a+y)%p.n]].push_back(y);
            for(auto& positions:list)for(int j=0;j<int(positions.size());j++){
                int m=positions.size(),y=positions[j];
                digit[a][y]={m,j};
                for(int i=0;i<m;i++)if(i!=j)bad[y][m][i]|=Bits(1)<<a;
            }
        }
        for(auto [g,y,t]:p.events){
            rows[g].push_back({g,y,t});clocks[t].push_back({g,y,t});
        }
        Tape t;
        for(auto& v:t)v.fill(-1);
        for(int g=0;g<p.k;g++){
            for(Bits b=d[g];b;b&=b-1){
                int a=ix(b);
                for(auto e:rows[g]){
                    auto [m,o]=digit[a][e.rank];
                    auto& x=t[e.t][m];
                    if(x>=0 && x!=o)d[g]&=~(Bits(1)<<a);
                    x=o;
                }
                for(auto e:rows[g])t[e.t].fill(-1);
            }
            if(!d[g])return false;
        }
        return search(d,t,0);
    }
    bool search(Domain& d,Tape& tape,int level){
        p.enter(level);
        int g=-1,cost=0,w=1;
        for(int j=p.k-1;j>=0;j--)if(d[j]){
            int c=count1(d[j]),v=2+int(rows[j].size())+min(20,fail[j]/20);
            if(g<0 || c*w<cost*v){g=j;cost=c;w=v;}
        }
        if(g<0)return true;
        for(Bits b=d[g];b;){
            int a=b>>64?127-__builtin_clzll(b>>64):63-__builtin_clzll(b);
            b^=Bits(1)<<a;
            p.probes++;
            Domain next=d;next[g]=0;
            Tape t=tape;
            bool valid=true;
            for(auto e:rows[g]){
                auto [m,o]=digit[a][e.rank];
                auto& x=t[e.t][m];
                if(x>=0){if(x!=o){valid=false;break;}continue;}
                x=o;
                for(auto v:clocks[e.t])if(next[v.row]){
                    if(!(next[v.row]&=~bad[v.rank][m][o])){
                        fail[v.row]++;valid=false;break;
                    }
                }
                if(!valid)break;
            }
            if(valid && search(next,t,level+1)){p.a[g]=a;return true;}
        }
        return false;
    }
};
}
int main(int argc,char** argv){
    assert(argc==2);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    while(true){
        Problem p;int length,pin;
        if(!(cin>>p.n>>p.k>>p.T>>length>>pin>>p.limit))return 0;
#ifdef GUIDE
        prefer=pin>=2;pin%=2;
#endif
        p.start=clock();
        p.book.resize(p.n);for(int& x:p.book)cin>>x;
        p.events.resize(length);
        for(auto& e:p.events)cin>>e[0]>>e[1]>>e[2];
        Domain d;d.fill((Bits(1)<<p.n)-1);
        if(pin)for(int j=0;j<p.k;j++){int a;cin>>a;if(a>=0)d[j]=Bits(1)<<a;}
        string state;
        try{
            bool ok=string(argv[1])=="pairs"?Pairwise(p).solve(d):Forward(p).solve(d);
            state=ok?"yes":"no";
        }catch(Cap&){state="cap";}
        cout<<state<<' '<<p.nodes<<' '<<p.probes<<' '<<p.depth<<' '<<p.elapsed();
        if(state=="yes")for(int j=0;j<p.k;j++)cout<<' '<<p.a[j];
        cout<<endl;
    }
}
