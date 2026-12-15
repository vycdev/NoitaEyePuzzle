// W827. No names or alphabet. A solution only needs to commit rows it uses.
// Search by inverse slot trajectories. Check with live labelled decks.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <ctime>
#include <map>
#include <utility>
#include <vector>
namespace {
using namespace std;
using B=uint8_t;
using U=unsigned __int128;
using L=long long;
constexpr int N=83;
constexpr int T=143;
using Deck=array<B,N>;
U bit(int i){return U(1)<<i;}
int first(U u){assert(u); return uint64_t(u)?__builtin_ctzll(u):64+__builtin_ctzll(u>>64);}
int count(U x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
#define EACH(i,x) for(U rest_##i=(x), i=0; rest_##i && ((i=first(rest_##i)),true);rest_##i&=rest_##i-1)
struct List {
    U rows=0;
    U js[N];
    void add(int r,U mask){
        if(!mask)return;
        if(rows&bit(r))js[r]|=mask;
        else {rows|=bit(r);js[r]=mask;}
    }
    void include(const List&b){
        EACH(r,b.rows) add(r,b.js[r]);
    }
    bool has(int r,int j)const{return (rows&bit(r)) && (js[r]&bit(j));}
    int size()const{
        int n=0;EACH(r,rows)n+=count(js[r]);return n;
    }
    void equal(const List&b)const{
        assert(rows==b.rows);
        EACH(r,rows)assert(js[r]==b.js[r]);
    }
    void remove(int r,int j){
        assert(has(r,j));
        if(!(js[r]^=bit(j)))rows^=bit(r);
    }
};
struct Event{
    int h,t,g;
};
struct Problem{
    int n,H;
    const B *b,*s,*q,*w;
    U all,mandatory=0;
    Deck start{},inv{};
    int id[9][T]{};
    vector<Event> events;
    B lands[N][N]; // independent physical positions of the printed card
    U bad[N][N]{};
    Problem(int n,int H,const B*b,const B*s,const B*q,const B*w):n(n),H(H),b(b),s(s),q(q),w(w),all(bit(n)-1){
        for(int i=0;i<n;i++){start[b[i]]=i;inv[s[i]]=i;}
        for(int r=0;r<n;r++){
            for(int j=0;j<n;j++){
                Deck d;
                copy_n(s,n,d.begin());
                swap(d[q[r]],d[j]);
                int dst=find(d.begin(),d.begin()+n,r)-d.begin();
                assert(dst==move(r,j,r));
                lands[r][j]=dst;
                bad[r][dst]|=bit(j);
            }
        }
        // Interleave panels. Identical histories always have identical readers.
        map<pair<int,int>,int> trie;
        for(int t=0;t<T;t++)for(int h=0;h<H;h++)if(t<w[T*h]){
            int g=w[T*h+t+1],parent=t?id[h][t-1]:-1;
            auto [i,newNode]=trie.emplace(make_pair(parent,g),int(events.size()));
            if(newNode)events.push_back({h,t,g});
            id[h][t]=i->second;
            if(!t)mandatory|=bit(start[g]);
        }
    }
    int move(int r,int j,int x)const{
        int z=inv[x],a=q[r];
        return z==a?j:z==j?a:z;
    }
};
struct Cap{};
enum {NODES,CHILD,HITS,AUDIT,DEAD0,DEADH,DEADB,PAIR,OVER,LONGEST,EVENTS,EARLY,MAXWIDTH,
      FINALDEPTH,MAXDEPTH,HITCAND,NARROW,
#ifdef CONDITION
      CONDITIONAL,SKIPPED,
#endif
#ifdef LAST
      LASTROW,BITS,PLANES,
#endif
      NSTATS};
// Earlier events in a clause are the sources of all redirects.
// A query may see more than one touched card along its path.
struct Evidence{
    int source[N];
    U bank,forbidden;
    U choices[N];
    int events=0;
    vector<int> used;
    int a[N+1],b[N+1],len=0,over=-1;
    U excess=0;
    void reset(){bank=forbidden=excess=0;len=events=0;over=-1;used.clear();}
    void add(int r,int e){
        if(bank&bit(r))return;
        bank|=bit(r);
        source[r]=e;
        used.push_back(r);
    }
    void pair(int x,int y){a[len]=x;b[len]=y;len++;}
};
struct Engine {
    const Problem&p;
    int k,limit,cap,horizon;
    const B *guide;
    clock_t end;
    L *stats;
    B y[N];
    U banned[N]{},auditDomain[N];
    int reader[9*T]{};
    Deck live[9*T]; // positions after the provisional exchange
    Evidence work;
    List lists[N+1],checkList;
    int order[N+1],width[N+1];
    // Storage for the exact list-intersection decisions
    int pickR[N]{},pickJ[N]{};
    Engine(const Problem&p,int k,int limit,int cap,int horizon,const B*g,double seconds,L*stats)
    :p(p),k(k),limit(limit),cap(cap),horizon(horizon),guide(g),
     end(clock()+seconds*CLOCKS_PER_SEC),stats(stats){
        copy_n(p.q,p.n,y);
        for(int i=0;i<p.n;i++) auditDomain[i]=p.all^bit(p.q[i]);
        work.used.reserve(p.n);
        fill_n(stats,NSTATS,0);
    }
    void budget(){
        if(stats[CHILD]>cap || (!(stats[NODES]&2047) && clock()>end))throw Cap{};
    }
    // Must use committed rows. Check both forced sets and their landings.
    bool prepare(U marked,int room){
        Evidence &v=work;
        v.reset();
        U must=marked|p.mandatory;
        U replay=0;
        for(int h=0;h<p.H;h++)if(p.w[h*T]){
            int x=find(p.b,p.b+p.n,p.w[h*T+1])-p.b;
            replay|=bit(x);
        }
        for(int r=0;r<p.n;r++)if(y[r]!=p.q[r])replay|=bit(r);
        assert(replay==must);
        EACH(r,must)v.add(r,-1);
        EACH(r,marked)v.forbidden|=bit(p.move(r,y[r],r));
        U blocked=0;
        EACH(r,marked)blocked|=bit(p.lands[r][y[r]]);
        assert(v.forbidden==blocked);
        if((v.forbidden&must) || count(must)>limit)return false;
        U none=v.forbidden|marked;
        if(room)for(int r=0;r<p.n;r++){
            U d=0;
            if(!(none&bit(r))){
                U exclude=must|bit(r);
                int a=p.q[r],l=p.inv[r];
                d=p.all&~(banned[r]|bit(a));
                if(l==a)d&=~exclude;
                else if(exclude&bit(l))d&=(exclude&bit(a))?0:bit(l);
                else if(exclude&bit(a))d&=~bit(l);
                U valid=auditDomain[r];
                EACH(j,exclude)valid&=~p.bad[r][j];
                assert(d==valid);
            }
            v.choices[r]=d;
        }
        return true;
    }
    // Derive every distinct required pair by position. Also assemble the
    // live decks and check which slot really holds the request and its landing.
    bool collect(int length,int room){
        auto &v=work;
        for(; v.events<int(p.events.size());v.events++){
            int e=v.events;
            auto [h,t,g]=p.events[e];
            if(t>=length)break;
            int x=p.start[g];
            for(int i=0;i<t;i++){
                int r=reader[p.id[h][i]];
                x=p.move(r,y[r],x);
            }
            reader[e]=x;
            const B *prior=t?live[p.id[h][t-1]].data():p.b;
            assert(prior[x]==g);
            B *now=live[e].data();
            for(int j=0;j<p.n;j++)now[j]=prior[p.s[j]];
            swap(now[p.q[x]],now[y[x]]);
            assert(now[p.move(x,y[x],x)]==g);
            v.add(x,e);
            stats[EVENTS]++;
            stats[LONGEST]=max<L>(stats[LONGEST],t+1);
            // At the budget there are no remaining repairs. A physical
            // collision is already a checked empty list.
            if(!room){
                v.forbidden|=bit(p.move(x,y[x],x));
                if((v.bank&v.forbidden) || int(v.used.size())>limit){
                    U seen=p.mandatory,land=0;
                    for(int j=0;j<p.n;j++)if(y[j]!=p.q[j]){
                        seen|=bit(j);
                        land|=bit(p.lands[j][y[j]]);
                    }
                    for(int z=0;z<=e;z++){
                        seen|=bit(reader[z]);
                        land|=bit(p.lands[reader[z]][y[reader[z]]]);
                    }
                    assert((seen&land) || count(seen)>limit);
                    return false;
                }
            }
        }
        if(!room)return true;
        for(int r:v.used){
            int d=p.move(r,y[r],r);
            if(v.bank&bit(d))v.pair(r,d);
        }
        if(int(v.used.size())>limit){
            v.over=v.len++;
            for(int j=0;j<=limit;j++)v.excess|=bit(v.used[j]);
        }
        return true;
    }
    // Test a change to the path of glyph g at each earlier clock, with
    // all earlier reads fixed. Include the same changes for ALL intervening
    // requests, because they can redirect a later reader.
    void path(List&out,int e){
        if(e<0)return;
        auto [h,last,ignore]=p.events[e];
        for(int t=1;t<=last;t++){
            int g=p.w[h*T+1+t],x=p.start[g];
            for(int i=0;i<t;i++){
                int r=reader[p.id[h][i]],z=p.inv[x],a=p.q[r];
                out.add(r,work.choices[r]&(z==a?p.all:bit(z)));
                x=z==a?y[r]:z==y[r]?a:z;
            }
            assert(x==reader[p.id[h][t]]);
        }
    }
    // Independent check, working backwards over the literal decks.
    // Ask which end of each possible exchange contains a later request.
    void physical(List&out,int e){
        if(e<0)return;
        auto [h,t,g]=p.events[e];
        U need=0;
        for(int i=t-1;i>=0;i--){
            need|=bit(p.w[h*T+2+i]);
            int a=p.id[h][i],r=reader[a];
            U d=work.choices[r];
            if(!d)continue;
            assert(y[r]==p.q[r]);
            const auto &deck=live[a];
            if(need&bit(deck[p.q[r]]))out.add(r,d);
            else{
                // Read the partner of each later request off the deck.
                U candidates=0;
                for(int j=0;j<p.n;j++)if(need&bit(deck[j]))candidates|=bit(j);
                out.add(r,d&candidates);
            }
        }
    }
    bool build(){
        Evidence &v=work;
        for(int i=0;i<v.len;i++){
            List &c=lists[i],&d=checkList;
            c.rows=d.rows=0;
            if(i==v.over){
                stats[OVER]++;
                assert(count(v.excess)==limit+1);
                EACH(r,v.excess){
                    path(c,v.source[r]);
                    physical(d,v.source[r]);
                }
            }else{
                stats[PAIR]++;
                int x=v.a[i],z=v.b[i];
                assert(p.lands[x][y[x]]==z);
                path(c,v.source[x]);path(c,v.source[z]);
                physical(d,v.source[z]);physical(d,v.source[x]);
                // A fixed contributing reader can also change its own landing.
                int l=p.inv[x];
                U direct=v.choices[x]&(p.q[x]==l?p.all:bit(l));
                c.add(x,direct);
                d.add(x,v.choices[x]&~p.bad[x][z]);
                if(!direct && c.rows)stats[EARLY]++;
            }
            c.equal(d);
            order[i]=i;
            width[i]=c.size();
            if(!width[i])return false;
        }
        sort(order,order+v.len,[&](int a,int b){
            return width[a]<width[b] || (width[a]==width[b] && a<b);
        });
        return true;
    }
#ifdef CONDITION
#include "conditional.hpp"
#endif
    // Exact decision on the necessary lists alone. Shortest first, track
    // selected pairs explicitly. This may accept combinations which later
    // turn out to be incompatible on the actual panels.
    bool hit(int index,int depth,int room,U chosen){
        stats[HITS]++;
        while(index<work.len){
            const auto &c=lists[order[index]];
            int i=0;
            while(i<depth && !c.has(pickR[i],pickJ[i]))i++;
            if(i==depth)break;
            index++;
        }
        if(index==work.len)return true;
        if(!room)return false;
        const auto &c=lists[order[index]];
        EACH(r,c.rows&~chosen){
            U choices=c.js[r];
#ifdef CONDITION
            choices=keep(r,choices);
#endif
            EACH(j,choices){
                stats[HITCAND]++;
                if(!(stats[HITCAND]&65535) && clock()>end)throw Cap{};
                pickR[depth]=r;pickJ[depth]=j;
                if(hit(index+1,depth+1,room-1,chosen|bit(r)))return true;
            }
        }
        return false;
    }
    // Prove any no-hit decision a second way. Keep a bit for each unhit
    // conflict, and remove all conflicts a chosen candidate touches at once.
    bool cover(U need,U rows,int left){
        stats[AUDIT]++;
        if(!need)return true;
        if(!left)return false;
        int pos=first(need);
        EACH(i,need)if(width[i]<=width[pos])pos=i;
        const List &c=lists[pos];
        EACH(r,c.rows&rows){
            U js=c.js[r];
#ifdef CONDITION
            js=recheck(r,js);
#endif
            if(left==1){
                EACH(i,need){
                    if(!(lists[i].rows&bit(r))){js=0;break;}
                    js&=lists[i].js[r];
                    if(!js)break;
                }
                if(js)return true;
            }else{
                EACH(j,js){
                    U todo=0;
                    EACH(i,need)if(!lists[i].has(r,j))todo|=bit(i);
                    if(cover(todo,rows^bit(r),left-1))return true;
                }
            }
        }
        return false;
    }
#ifdef LAST
#include "last.hpp"
#endif
    void witness(U marked){
        U bank=0,land=0;
        for(int h=0;h<p.H;h++){
            Deck d,prev;
            copy_n(p.b,p.n,d.begin());
            for(int t=0;t<p.w[h*T];t++){
                int g=p.w[h*T+1+t],r=find(d.begin(),d.begin()+p.n,g)-d.begin();
                assert(r==reader[p.id[h][t]]);
                bank|=bit(r);
                prev=d;
                for(int j=0;j<p.n;j++)d[j]=prev[p.s[j]];
                swap(d[p.q[r]],d[y[r]]);
                land|=bit(find(d.begin(),d.begin()+p.n,g)-d.begin());
                assert(d[p.move(r,y[r],r)]==g);
            }
        }
        assert(!(bank&land) && count(bank)<=limit && count(marked)<=k);
        stats[FINALDEPTH]=count(marked);
    }
    bool search(int room,U marked){
        ++stats[NODES];
        budget();
        stats[MAXDEPTH]=max<L>(stats[MAXDEPTH],k-room);
        assert(k-room==count(marked));
        if(!prepare(marked,room)){stats[DEADB]++;return false;}
        int length=horizon;
        for(;;){
            if(!collect(length,room)){stats[DEAD0]++;return false;}
            if(work.len)break;
            if(work.events==int(p.events.size())){witness(marked);return true;}
            length=min(T,2*length);
        }
        assert(room);
        if(!build()){stats[DEAD0]++;return false;}
        if(!hit(0,0,room,0)){
            assert(!cover(bit(work.len)-1,p.all,room));
            stats[DEADH]++;return false;
        }
        int a=order[0];
        for(int i=0;i<work.len;i++)assert(width[a]<=width[i]);
        stats[MAXWIDTH]=max<L>(stats[MAXWIDTH],width[a]);
        if(width[a]==1)stats[NARROW]++;
#ifdef LAST
        if(room==1)return last(a,marked);
#endif
        // work is shared, so copy the decision list before any recursion.
        // Set subtraction is the independent audit of the child sequence.
        List remaining,earlier;
        remaining.include(lists[a]);
        vector<pair<int,int>> branches;
        branches.reserve(width[a]);
        for(int r=0;r<p.n;r++)if(remaining.rows&bit(r)){
            EACH(j,remaining.js[r])branches.emplace_back(r,j);
        }
        assert(int(branches.size())==width[a]);
        if(guide){
            auto it=find_if(branches.begin(),branches.end(),
                            [&](auto v){return guide[v.first]==v.second;});
            assert(it!=branches.end());
            iter_swap(branches.begin(),it);
        }
#ifdef CONDITION
        List deleted;
        prune(room,branches,deleted);
#endif
        for(auto [r,j]:branches){
            assert(y[r]==p.q[r] && j!=p.q[r] && !(marked&bit(r)));
            assert(auditDomain[r]&bit(j));
            remaining.remove(r,j);
            EACH(x,earlier.rows)assert(!(auditDomain[x]&earlier.js[x]) &&
                                         !(earlier.js[x]&~banned[x]));
#ifdef CONDITION
            if(!deleted.has(r,j))
#endif
            {
            if(stats[CHILD]>=cap)throw Cap{};
            stats[CHILD]++;
            y[r]=j;
            if(search(room-1,marked|bit(r)))return true;
            y[r]=p.q[r];
            }
            banned[r]|=bit(j);
            auditDomain[r]^=bit(j);
            earlier.add(r,bit(j));
        }
        assert(!remaining.rows);
        EACH(r,earlier.rows){
            banned[r]^=earlier.js[r];
            auditDomain[r]|=earlier.js[r];
            assert(auditDomain[r]==(p.all&~(banned[r]|bit(p.q[r]))));
        }
        return false;
    }
};
}
extern "C" int repair(int n,int h,const B*b,const B*s,const B*q,const B*w,int k,int limit,
                      int cap,int horizon,const B*guide,double seconds,L*stats){
    assert(n>=2 && n<=N && h>0 && h<=9 && k>=0 && k<=n && horizon>0);
    Problem p(n,h,b,s,q,w);
    Engine e(p,k,limit,cap,horizon,guide,seconds,stats);
    int status;
    try{status=e.search(k,0);}
    catch(Cap&){return -1;}
    L terminals=0;
#ifdef LAST
    terminals=stats[LASTROW];
#endif
    assert(stats[NODES]+terminals==stats[CHILD]+1 && stats[CHILD]<=cap);
    return status;
}
