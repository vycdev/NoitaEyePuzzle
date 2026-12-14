#include "model.hpp"
#include <map>
#include <set>
#include <tuple>
#include <stdexcept>
using namespace std;
namespace{
constexpr int T=136;
#ifdef ONE_WAY
constexpr bool bijective=false;
#else
constexpr bool bijective=true;
#endif
#ifdef AFTER
constexpr bool delayed=true;
#else
constexpr bool delayed=false;
#endif
struct Arc {int x,y,t;};
struct Event {int start,y;};
struct Token {
    Mask u;
    vector<int> part;
    bool operator<(const Token &b)const{
        return u!=b.u?u<b.u:part<b.part;
    }
};
struct Paths {
    int n,stop;
    vector<Event> e;
    vector<int> times[N];
    vector<int> order;
    int charged=0,proven=0;
    long long leaves=0,starts=0;
    Mask volume=0,choose[N+1][N+1]{};
    set<Token> candidates;
    vector<Mask> valid;
    Paths(const Packet&p,int lim):n(p.n),stop(lim){
        for(int i=0;i<=n;i++){
            choose[i][i]=choose[i][0]=1;
            for(int j=1;j<i;j++)choose[i][j]=choose[i-1][j]+choose[i-1][j-1];
        }
        for(const auto&r:p.rows){
            int a=e.size();assert(r.size()<=T);
            for(int y:r){times[y].push_back(e.size());e.push_back({a,y});}
        }
        Mask unseen=bit(n)-1;
        for(int j=0;j<T;j++)for(auto&r:p.rows)if(j<int(r.size())&&(unseen&bit(r[j]))){
            order.push_back(r[j]);unseen^=bit(r[j]);
        }
        for(;unseen;unseen&=unseen-1)order.push_back(low(unseen));
    }
    // Iterate events by mandatory target. If the nearest possible
    // predecessor is not yet fixed, leave this transition unconstrained.
    int first[N+1],second[N+1],mark[N+1]{},stamp=0;
    bool reject(Mask yes,Mask free){
        ++stamp;
        if(countbits(yes)<3)return false;
        for(Mask u=yes;u;u&=u-1){
            int y=low(u),a=-1,b=-1;
            for(int i:times[y]){
                int j=i,prior=n;
                while(j>e[i].start){
                    int z=e[--j].y;
                    if((yes|free)&bit(z)){prior=z;break;}
                }
                if(free&bit(prior))continue;
                if(bijective&&prior<n&&prior!=a&&prior!=b){
                    if(a<0)a=prior;
                    else if(b<0)b=prior;
                    else return true;
                }
                if(mark[prior]!=stamp){
                    first[prior]=y;second[prior]=-1;mark[prior]=stamp;
                }else if(first[prior]!=y && second[prior]!=y){
                    if(second[prior]!=-1)return true;
                    second[prior]=y;
                }
            }
        }
        return false;
    }
    bool replay(Mask yes,Mask free)const{
        // Independently walk forward through fixed stretches.
        Mask to[N+1]={},from[N]={};
        int prev=n;
        for(int i=0;i<int(e.size());i++){
            int y=e[i].y;
            if(e[i].start==i)prev=n;
            if(free&bit(y))prev=-1;
            if(!(yes&bit(y)))continue;
            if(prev>=0){
                to[prev]|=bit(y);
                if(countbits(to[prev])>2)return true;
                if(bijective&&prev<n){
                    from[y]|=bit(prev);
                    if(countbits(from[y])>2)return true;
                }
            }
            prev=y;
        }
        return false;
    }
    // Compare equations in a parity DSU with literal conflict edges.
    struct Parity{
        int parent[T],flip[T]={};
        Parity(){iota(parent,parent+T,0);}
        int find(int v){
            if(parent[v]!=v){
                int x=parent[v];parent[v]=find(x);flip[v]^=flip[x];
            }
            return parent[v];
        }
        bool opposite(int u,int v){
            int x=find(u),y=find(v),d=flip[u]^flip[v]^1;
            if(x==y)return !d;
            if(x>y)swap(x,y);
            parent[y]=x;flip[y]=d;
            return true;
        }
        vector<int> code(){
            vector<int> result;
            for(int j=0;j<T;j++){
                int x=find(j);
                if(x!=j)result.push_back(2*(T*j+x)+flip[j]);
            }
            return result;
        }
    };
    bool graph(const vector<Arc>&arcs,vector<int>&code){
        Parity p;
        for(size_t j=0;j<arcs.size();j++)for(size_t i=0;i<j;i++)
            if((arcs[i].x==arcs[j].x || bijective) &&
               (arcs[i].x==arcs[j].x)!=(arcs[i].y==arcs[j].y) &&
               !p.opposite(arcs[i].t,arcs[j].t))return false;
        code=p.code();
        return true;
    }
    bool alternate(Mask u,int z,vector<int>&code){
        // Recreate each transition by looking back from its target.
        vector<pair<int,int>> after[N],before[N];
        vector<int> edge[T];
        for(Mask w=u;w;w&=w-1){
            int y=low(w);
            for(int i:times[y]){
                int x=z,prior=-1;
                for(int j=i-1;j>=e[i].start;j--)if(u&bit(e[j].y)){x=e[j].y;prior=j;break;}
                if(delayed && prior<0){if(y!=z)return false;continue;}
                int t=(delayed?prior:i)-e[i].start;
                for(auto [v,k]:after[x])if(v!=y){edge[t].push_back(k);edge[k].push_back(t);}
                if(bijective)for(auto [v,k]:before[y])if(v!=x){edge[t].push_back(k);edge[k].push_back(t);}
                after[x].emplace_back(y,t);before[y].emplace_back(x,t);
            }
        }
        int col[T];fill_n(col,T,-1);
        for(int i=0;i<T;i++)if(col[i]<0&&!edge[i].empty()){
            col[i]=0;vector<int> work{i};
            for(size_t a=0;a<work.size();a++){
                int x=work[a];
                for(int y:edge[x]){
                    if(col[y]<0){
                        col[y]=1-col[x];work.push_back(y);
                        code.push_back(2*(T*y+i)+col[y]);
                    }else if(col[y]==col[x])return false;
                }
            }
        }
        sort(code.begin(),code.end());
        return true;
    }
    bool test(Mask u,int z,bool collect,const vector<int>&tape={}){
        vector<Arc> arcs;
        int x=z,last=-1;
        bool legal=true;
        for(int i=0;i<int(e.size());i++){
            if(e[i].start==i){x=z;last=-1;}
            int y=e[i].y;
            if(!(u&bit(y)))continue;
            if(delayed&&last<0)legal &= y==z;
            else arcs.push_back({x,y,delayed?last:i-e[i].start});
            x=y;last=i-e[i].start;
        }
        vector<int> a,b;
        bool ok=legal&&graph(arcs,a);
        assert(alternate(u,z,b)==ok&&(!ok||a==b));
        if(!tape.empty()){
            assert(ok);
            for(int h:a)assert((tape[h/2/T]^tape[h/2%T])==h%2);
        }
        if(ok&&collect)candidates.insert(Token{u,a});
        return ok;
    }
#ifdef HIT
#include "hit.hpp"
#endif
    void dfs(Mask yes,Mask free){
        if(charged>=5000000 || (!(charged&4095)&&double(clock())/CLOCKS_PER_SEC>=1798))throw runtime_error("cap");
        ++charged;
        int f=countbits(free),a=countbits(yes);
        if(f+a<2)return;
        if(a==stop)free=0;
        if(a+f==2){yes|=free;free=0;}
        bool conflict=reject(yes,free);
        if(conflict)assert(replay(yes,free));
#ifdef HIT
        if(!conflict)conflict=lack(yes,free);
#endif
        if(conflict){
            proven++;
            for(int j=max(0,2-a);j<=min(f,stop-a);j++)volume+=choose[f][j];
            return;
        }
        if(!free){
            leaves++;volume++;
            bool hit=false;
            for(Mask w=yes;w;w&=w-1){hit|=test(yes,low(w),true);starts++;}
            if(hit)valid.push_back(yes);
            return;
        }
        int y=order[n-f];
        assert(free&bit(y));
        dfs(yes|bit(y),free^bit(y));
        dfs(yes,free^bit(y));
    }
    void validate(){
        Mask target=0;
        for(int j=2;j<=stop;j++)target+=choose[n][j];
        assert(volume==target);
    }
};
}
#ifndef COVER
int main(){
    Packet p;
    int nrows,hi,queries;
    while(cin>>p.n>>nrows>>hi>>queries){
        p.rows.resize(nrows);
        for(auto&row:p.rows){
            int len;cin>>len;row.resize(len);
            for(int&y:row)cin>>y;
        }
        clock_t t=clock();
        Paths s(p,hi);
        for(int i=0;i<queries;i++){
            int len,z,l;
            cin>>len>>z>>l;
            Mask u=0;
            for(int j=0;j<len;j++){int y;cin>>y;u|=bit(y);}
            vector<int> tape(l);
            for(int&b:tape)cin>>b;
            Mask yes=0,free=bit(p.n)-1;
            for(int y:s.order){
                free^=bit(y);
                if(u&bit(y))yes|=bit(y);
                assert(!s.reject(yes,free)&&!s.replay(yes,free));
#ifdef HIT
                assert(!s.lack(yes,free));
#endif
            }
            assert(s.test(u,z,false,tape));
        }
        try{
            if(hi>1){s.dfs(0,bit(p.n)-1);s.validate();}
            cout<<s.charged<<" "<<s.proven<<" "<<s.leaves<<" "<<s.starts<<" "<<s.candidates.size()<<" "
                <<digits(s.volume)<<" "<<clock()-t;
            for(auto u:s.valid)cout<<" "<<digits(u);
#ifdef HIT
            cout<<" |";
            for(const auto& token:s.candidates)if(countbits(token.u)>2){
                cout<<" "<<digits(token.u);
                for(auto h:token.part)cout<<","<<h;
            }
#endif
            cout<<endl;
        }catch(runtime_error&){cout<<"CAP "<<s.charged<<" "<<clock()-t<<endl;}
    }
}
#endif
