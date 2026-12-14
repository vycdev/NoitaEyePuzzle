#include "model.hpp"
#include <tuple>
#include <stdexcept>
using namespace std;
namespace {
constexpr int MAXQ=56;
struct Visit {int y,b,first;};
struct Trace {
    int n,q;
    vector<Visit> e;
    vector<int> times[N];
    vector<int> order;
    Trace(const Packet&p,int buckets,bool check):n(p.n),q(buckets){
        Mask unseen=bit(n)-1;
        for(auto &row:p.rows){
            int first=e.size();
            int64_t s=p.origin;
            for(int y:row){
                int b=0;
                if(check){
                    s=16807*(s%127773)-2836*(s/127773);
                    if(s<=0)s+=P;
                    while(b<q-1 && 2*s*(q-p.mode)>=(2LL*(b+1)-p.mode)*P)b++;
                }else{
                    s=s*16807%P;
                    b=(s*(q-p.mode)+int64_t(p.mode)*(P/2))/P;
                }
                times[y].push_back(e.size());
                e.push_back({y,b,first});
            }
        }
        // Earliest appearance in interleaved streams.
        for(int t=0;;t++){
            bool active=false;
            for(auto&row:p.rows)if(t<int(row.size())){
                int y=row[t];
                if(unseen&bit(y)){order.push_back(y);unseen^=bit(y);}
                active=true;
            }
            if(!active)break;
        }
        for(;unseen;unseen&=unseen-1)order.push_back(low(unseen));
    }
};
#include "pairs.hpp"
// A record >=0 is a binary split. -1 denotes a forced contradiction,
// -2 denotes a complete legal subset, -3 an empty size range.
struct Search {
    Trace &tr;
    int lower,upper,remaining;
    Bans bad{};
    bool active=false;
    vector<int8_t> log;
    vector<Mask> good;
    Mask common[N][MAXQ];
    int prev[N][MAXQ],out[N][MAXQ];
    uint64_t stamp[N][MAXQ]{},stamp2[N][MAXQ]{},serial=0;
    Search(Trace &t,int lo,int hi,int cap):tr(t),lower(lo),upper(hi),remaining(cap){}
    bool reject(Mask yes,Mask free){
        ++serial;
        Mask reset=yes|free;
        // A forced reset -> y is allowed to be preceded by any one
        // fixed pool member. Handle collisions with known transitions.
        int head[MAXQ];fill_n(head,tr.q,-1);
        Mask known[MAXQ]={};
        for(Mask u=yes;u;u&=u-1){
            int y=low(u);
            for(int i:tr.times[y]){
                const Visit &a=tr.e[i];
                int b=a.b;
                Mask possible=0;
                int pred=-1;
                for(int j=i-1;j>=a.first;--j){
                    int z=tr.e[j].y;
                    if(yes&bit(z)){pred=z;break;}
                    possible |= free&bit(z);
                }
                if(stamp[y][b]!=serial){
                    common[y][b]=yes|free;prev[y][b]=-1;stamp[y][b]=serial;
                }
                if(pred>=0){
                    common[y][b]&=possible|bit(pred);
                    if(!common[y][b])return true;
                }
                if(possible)continue;
                if(pred<0){
                    if(head[b]>=0&&head[b]!=y)return true;
                    head[b]=y;
                }else{
                    if(stamp2[pred][b]==serial && out[pred][b]!=y)return true;
                    stamp2[pred][b]=serial;out[pred][b]=y;
                    prev[y][b]=pred;
                    known[b]|=bit(pred);
                }
            }
        }
        for(int b=0;b<tr.q;b++)if(head[b]>=0){
            int y=head[b];
            reset &= common[y][b];
            if(prev[y][b]<0)reset &= ~known[b];
        }
        return !reset;
    }
    void dfs(Mask yes,Mask free){
        if(!remaining || (remaining%4096==0 && double(clock())/CLOCKS_PER_SEC>=1798))throw runtime_error("cap");
        --remaining;
        int in=countbits(yes),total=in+countbits(free);
        if(in>upper||total<lower){log.push_back(-3);return;}
        if(active){
            for(Mask t=yes;t;t&=t-1)free &= ~bad[low(t)];
            // Iteratively drop vertices lacking enough compatible members.
            Mask before;
            do{
                before=free;
                for(Mask t=free;t;t&=t-1){
                    int y=low(t);
                    if((bad[y]&bit(y)) || countbits((free|yes)&~bad[y])<lower)free^=bit(y);
                }
            }while(before!=free && in+countbits(free)>=lower);
            total=in+countbits(free);
            if(total<lower){log.push_back(-4);return;}
        }
        if(in==upper)free=0;
        if(total==lower){yes|=free;free=0;}
        if(reject(yes,free)){log.push_back(-1);return;}
        if(!free){log.push_back(-2);good.push_back(yes);return;}
        int next=-1;
        for(int y:tr.order)if(free&bit(y)){next=y;break;}
        assert(next>=0);
        log.push_back(next);
        dfs(yes|bit(next),free^bit(next));
        dfs(yes,free^bit(next));
    }
};
// Independent proof check. First determine possible previous ranks for each
// visit from prefix lists in the *other* implementation's event array.
// Enforce known transitions by explicitly comparing their pairs, allowing
// a start rank to be chosen. No access to search tables.
struct Check {
    Trace &t;
    const vector<int8_t>& log;
    int lo,hi;
    Bans bad{};
    bool active=false;
    size_t cursor=0;
    Mask total=0;
    vector<Mask> good;
    vector<int> group[N][MAXQ];
    vector<int> forced[MAXQ];
    Mask choose[N+1][N+1]{};
    Check(Trace&tr,const vector<int8_t>&l,int lower,int upper):t(tr),log(l),lo(lower),hi(upper){
        for(int x=0;x<=t.n;x++){
            choose[x][x]=choose[x][0]=1;
            for(int y=1;y<x;y++)choose[x][y]=choose[x-1][y-1]+choose[x-1][y];
        }
        for(int i=0;i<int(t.e.size());i++)group[t.e[i].y][t.e[i].b].push_back(i);
    }
    bool impossible(Mask yes,Mask free){
        for(int j=0;j<t.q;j++)forced[j].clear();
        Mask starts=yes|free;
        for(Mask u=yes;u;u&=u-1){
            int y=low(u);
            for(int b=0;b<t.q;b++){
                Mask common=yes|free;
                bool first=false;
                for(int pos:group[y][b]){
                    int pred=-1;
                    Mask maybe=0;
                    for(int i=pos;i>t.e[pos].first;){
                        auto v=t.e[--i].y;
                        if(bit(v)&yes){pred=v;break;}
                        if(bit(v)&free)maybe|=bit(v);
                    }
                    if(pred!=-1)common &= maybe|bit(pred);
                    if(!common)return true;
                    if(maybe)continue;
                    first |= pred==-1;
                    for(int code:forced[b]){
                        int z=code/(N+1),other=code%(N+1)-1;
                        if((other<0)==(pred<0)){
                            if((y==z)!=(other==pred))return true;
                        }else{
                            Mask v=bit(max(pred,other));
                            if(y==z)starts &= v;
                            else starts &= ~v;
                        }
                    }
                    forced[b].push_back(y*(N+1)+pred+1);
                }
                if(first)starts &= common;
                if(!starts)return true;
            }
        }
        return false;
    }
    void walk(Mask yes,Mask free){
        int a=countbits(yes),f=countbits(free);
        int rec=log.at(cursor++);
        if(a>hi||a+f<lo){assert(rec==-3);return;}
        if(active){
            // Simultaneous pruning, different from in-place DFS pruning.
            bool change=true;
            while(change && countbits(free)+a>=lo){
                Mask drop=0;
                for(Mask t=free;t;t&=t-1){
                    int y=low(t);
                    if((bad[y]&(yes|bit(y))) || countbits(bad[y]&(yes|free))>a+countbits(free)-lo)
                        drop|=bit(y);
                }
                free^=drop;change=drop!=0;
            }
            int g=countbits(free);
            for(int j=max(0,lo-a);j<=min(f,hi-a);j++)total+=choose[f][j]-choose[g][j];
            if(a+g<lo){assert(rec==-4);return;}
            f=g;
        }
        if(a==hi)free=0;
        if(a+f==lo){yes|=free;free=0;}
        if(rec>=0){
            assert(free&bit(rec));
            walk(yes+bit(rec),free-bit(rec));
            walk(yes,free-bit(rec));
            return;
        }
        if(rec==-1)assert(impossible(yes,free));
        else{
            assert(rec==-2 && !free && !impossible(yes,free));good.push_back(yes);
        }
        for(int j=max(0,lo-a);j<=min(f,hi-a);j++)total+=choose[f][j];
    }
    void run(){
        walk(0,bit(t.n)-1);
        Mask target=0;
        for(int m=lo;m<=hi;m++)target+=choose[t.n][m];
        assert(cursor==log.size()&&total==target);
    }
};
}
int main(){
    Packet p;
    int q,lo,hi,nrows,queries,cap;
    while(cin>>p.n>>p.origin>>p.mode>>q>>lo>>hi>>nrows>>queries>>cap){
        assert(p.n<=N && q>=1 && q<=MAXQ);
        p.rows.resize(nrows);
        for(auto&row:p.rows){
            int len;cin>>len;row.resize(len);
            for(int&y:row){cin>>y;assert(y>=0&&y<p.n);}
        }
        clock_t c=clock();
        Trace a(p,q,false), b(p,q,true);
        Search s(a,lo,hi,cap);
        Check v(b,s.log,lo,hi);
        if(lo==hi&&lo==q){
            s.active=v.active=true;
            s.bad=derive(a,q);
            v.bad=confirm(b,q);
            assert(s.bad==v.bad);
        }
        for(int j=0;j<queries;j++){
            int m,y;cin>>m;
            Mask u=0;
            for(int i=0;i<m;i++){cin>>y;u|=bit(y);}
            if(s.active){
                assert(m==q);
                for(Mask t=u;t;t&=t-1)assert(!(s.bad[low(t)]&u));
            }
            assert(!s.reject(u,0) && !v.impossible(u,0));
            // No intermediate node on the supplied path may be pruned.
            Mask yes=0,free=bit(p.n)-1;
            for(int x:a.order){
                if(u&bit(x))yes|=bit(x);
                free^=bit(x);
                assert(!s.reject(yes,free)&&!v.impossible(yes,free));
            }
        }
        try{
            if(hi>=lo)s.dfs(0,bit(p.n)-1);
            clock_t middle=clock();
            if(hi>=lo)v.run();
            assert(s.good==v.good);
            cout<<cap-s.remaining<<" "<<middle-c<<" "<<clock()-middle<<" "<<digits(v.total);
            for(Mask u:s.good)cout<<" "<<digits(u);
            cout<<endl;
        }catch(runtime_error&){
            cout<<"CAP "<<cap-s.remaining<<" "<<clock()-c<<endl;
        }
    }
}
