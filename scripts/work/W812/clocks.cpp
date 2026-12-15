// Two complete tests for a supplied pair. The first uses modular row
// differences. The second keeps actual digit variables on every clock.
#include <cstdint>
#include <ctime>
#include <cassert>
#include <algorithm>
#include <vector>
#include <array>
#include <utility>
using namespace std;

using U=uint32_t;
using Byte=uint8_t;
constexpr int MAX=30;
using Domains=array<U,MAX>;
static int idx(U bits){assert(bits);return __builtin_ctz(bits);}
static int pop(U bits){return __builtin_popcount(bits);}
static U one(int v){assert(v>=0 && v<=31);return 1u<<v;}
static bool single(U bits){return bits && !(bits&(bits-1));}

// A singleton in a permutation removes its value everywhere else.
static bool prune(Domains &d,U letters,bool &changed){
    U used=0;
    for(U q=letters;q;q&=q-1){
        U m=d[idx(q)];
        if(!m) return false;
        if(single(m)){
            if(m&used) return false;
            used|=m;
        }
    }
    for(U q=letters;q;q&=q-1){
        U &m=d[idx(q)];
        if(!single(m) && (m&used)){
            m&=~used;
            changed=true;
            if(!m) return false;
        }
    }
    return true;
}

static bool aug(const Domains &d,int j,U &seen,int *owners){
    while(U m=d[j]&~seen){
        int v=idx(m);
        seen|=one(v);
        if(owners[v]<0 || aug(d,owners[v],seen,owners)){
            owners[v]=j;
            return true;
        }
    }
    return false;
}
static bool possible(const Domains &d,U mask){
    int owners[MAX];
    fill(owners,owners+MAX,-1);
    for(U q=mask;q;q&=q-1){
        U seen=0;
        if(!aug(d,idx(q),seen,owners))return false;
    }
    return true;
}

static int choose(const Domains &d,U mask,const int *weight,bool reverse){
    int best=-1,score=100000;
    for(U q=mask;q;q&=q-1){
        int j=idx(q);
        if(single(d[j])) continue;
        int s=pop(d[j])*256-weight[j];
        if(s<score || (reverse && s==score)){best=j;score=s;}
    }
    return best;
}

static void complete(int n, const Domains &d, U mask,int *to){
    U used=0;
    for(int j=0;j<n;j++) if(mask&one(j)){
        assert(single(d[j]) && !(used&d[j]));
        used|=d[j]; to[j]=idx(d[j]);
    }
    U rest=(one(n)-1)&~used;
    for(int j=0;j<n;j++) if(!(mask&one(j))){
        to[j]=idx(rest); rest&=rest-1;
    }
}

struct Arc {
    int a,b,i,j; // previous and current letters in each excerpt
    int t;
    struct Option {int u,v,r,s;}; // columns and producing rows
    vector<Option> choices;
};
struct Limit {};
struct Solver {
    int n,m,len[2],common,longer;
    int required=-1,value=-1; // optional practice image query
    const Byte *x[2], *y[2], *Q, *C;
    const int8_t *D;
    U full, letters=0, previous=0;
    int wc[MAX]={},wp[MAX]={};
    int *out;
    int64_t *stats;
    double limit;
    Domains initial;
    vector<Arc> clocks;

    U rotate(U mask,int delta)const{
        if(delta<0)delta+=n;
        return ((mask<<delta)|(mask>>(n-delta)))&full;
    }
    int column(int h,int t,int r)const{
        return D[r*m+y[h][t]];
    }
    int forward(int h,int t,int r)const{
        for(int v=0;v<n;v++) if(Q[r*m+C[v]]==y[h][t]) return v;
        return -1;
    }

    bool setup(bool replay){
        full=one(n)-1;
        common=min(len[0],len[1]);
        longer=max(len[0],len[1]);
        initial.fill(full);
        for(int h=0;h<2;h++)for(int t=0;t<len[h];t++){
            int i=x[h][t];
            letters|=one(i); wc[i]++;
            U available=0;
            for(int r=0;r<n+(!t);r++){
                int u=replay?forward(h,t,r):column(h,t,r);
                if(u>=0) available|=one(u);
            }
            if(replay && i==required) available&=one(value);
            initial[i]&=available;
            if(!initial[i]) return false;
        }
        for(int t=0;t<common;t++){
            int i=x[0][t],j=x[1][t],a=t?x[0][t-1]:0,b=t?x[1][t-1]:0;
            if(t && a!=b){previous|=one(a)|one(b);wp[a]++;wp[b]++;}
            Arc arc{a,b,i,j,t,{}};
            // Primary reads inverse rows. Replay enumerates columns
            // forward and pairs their actual rows in the opposite order.
            if(!replay){
                for(int r=0;r<n+(!t);r++){
                    int u=column(0,t,r);
                    if(u<0 || !(initial[i]&one(u))) continue;
                    for(int s=0;s<n+(!t);s++){
                        if((a==b)!=(r==s)) continue;
                        int v=column(1,t,s);
                        if(v>=0 && (i==j)==(u==v) && (initial[j]&one(v)))
                            arc.choices.push_back({u,v,r,s});
                    }
                }
            }else{
                for(U h=initial[j];h;h&=h-1){
                    int v=idx(h);
                    for(int s=n-1+(!t);s>=0;s--){
                        if(Q[s*m+C[v]]!=y[1][t])continue;
                        for(U g=initial[i];g;g&=g-1){
                            int u=idx(g);
                            if(i==j?u!=v:u==v) continue;
                            for(int r=n-1+(!t);r>=0;r--){
                                if((a==b?r==s:r!=s) && Q[r*m+C[u]]==y[0][t])
                                    arc.choices.push_back({u,v,r,s});
                            }
                        }
                    }
                }
            }
            if(arc.choices.empty()) return false;
            clocks.push_back(std::move(arc));
        }
        return true;
    }

    bool keep(U &d,U support,bool &changed){
        if(!support)return false;
        if((d&support)!=d){d&=support;changed=true;}
        return d!=0;
    }

    bool finish(const Domains &cols,const Domains &rows,bool neg){
        int *sig=out,*p=out+n,*k=out+2*n;
        complete(n,cols,letters,sig);
        complete(n,rows,previous,p);
        if(neg)for(int j=0;j<n;j++)p[j]=(n-p[j])%n;
        for(int t=0;t<longer;t++){
            int z=0;
            for(;z<n+(!t);z++){
                bool ok=true;
                for(int h=0;h<2;h++)if(t<len[h]){
                    int r=t?(z+p[x[h][t-1]])%n:z;
                    if(Q[m*r+C[sig[x[h][t]]]]!=y[h][t])ok=false;
                }
                if(ok)break;
            }
            assert(z<n+(!t)); k[t]=z;
        }
        return true;
    }

    // One directed edge for each distinct unordered predecessor pair.
    // The opposite orientation changes the sign, including for even n.
    struct Link {int a,b;};
    vector<Link> links;
    int edge[64]={};
    U delta[64][MAX+1][MAX+1]={};

    bool primary(){
        if(!setup(false))return false;
        if(required>=0 && !(initial[required]&=one(value)))return false;
        for(auto &e:clocks) if(e.a!=e.b){
            int a=min(e.a,e.b), b=max(e.a,e.b);
            int k=0;
            while(k<int(links.size()) && (links[k].a!=a || links[k].b!=b))k++;
            if(k==int(links.size()))links.push_back({a,b});
            edge[e.t]=k;
            for(auto o:e.choices){
                int d=(n+(e.a==a?o.s-o.r:o.r-o.s))%n;
                delta[e.t][o.r][o.s]=one(d);
            }
        }
        Domains p;
        p.fill(full);
        // Only one translation gauge across all components.
        if(previous)p[max_element(wp,wp+n)-wp]=1;
        return differences(initial,p);
    }

    // Every path from a to b must allow the same nonzero modular
    // difference. Propagate from a temporary origin at each vertex.
    bool paths(U *diff){
        for(U roots=previous;roots;roots&=roots-1){
            int root=idx(roots);
            if(wp[root]<2)continue;
            Domains allowed;
            allowed.fill(full^1u); allowed[root]=1;
            bool change=true;
            while(change){
                change=false;
                for(size_t k=0;k<links.size();k++){
                    auto [a,b]=links[k];
                    if(allowed[a]==(full^1u) && allowed[b]==(full^1u))continue;
                    U u=0,v=0,real=0;
                    for(U m=diff[k];m;m&=m-1){
                        int d=idx(m);
                        U z=allowed[b]&rotate(allowed[a],d);
                        if(z){
                            real|=one(d);
                            u|=rotate(z,-d);
                            v|=z;
                        }
                    }
                    if(!keep(allowed[a],u,change)||!keep(allowed[b],v,change))return false;
                    diff[k]=real;
                }
                if(!prune(allowed,previous,change))return false;
            }
        }
        return true;
    }

    bool differences(Domains col, Domains p){
        if((++stats[0]%512)==0 && clock()>limit)throw Limit{};
        bool changed=true;
        while(changed){
            changed=false;
            if(!prune(col,letters,changed)||!prune(p,previous,changed))return false;
            U diff[64];
            fill(diff,diff+links.size(),full^1u);
            for(const auto &e:clocks) if(e.a!=e.b){
                U poss=0;
                for(auto o:e.choices)if((col[e.i]&one(o.u))&&(col[e.j]&one(o.v)))
                    poss|=delta[e.t][o.r][o.s];
                if(!(diff[edge[e.t]]&=poss))return false;
            }
            if(!paths(diff))return false;
            for(size_t k=0;k<links.size();k++){
                auto [a,b]=links[k];
                U u=0,v=0,real=0;
                for(U m=diff[k];m;m&=m-1){
                    int d=idx(m);
                    U reachable=p[b]&rotate(p[a],d);
                    if(reachable){
                        real|=one(d);
                        u|=rotate(reachable,-d);
                        v|=reachable;
                    }
                }
                if(!keep(p[a],u,changed)||!keep(p[b],v,changed))return false;
                diff[k]=real;
            }
            for(const auto &e:clocks){
                U u=0,v=0;
                for(auto o:e.choices){
                    if(!(col[e.i]&one(o.u)) || !(col[e.j]&one(o.v)))continue;
                    if(e.a!=e.b && !(diff[edge[e.t]]&delta[e.t][o.r][o.s]))continue;
                    u|=one(o.u);v|=one(o.v);
                }
                if(!keep(col[e.i],u,changed)||!keep(col[e.j],v,changed))return false;
            }
        }
        if(!possible(col,letters)||!possible(p,previous))return false;
        int j=choose(col,letters,wc,false);
        if(j>=0){
            for(U m=col[j];m;m&=m-1){
                col[j]=m&-m;
                if(differences(col,p))return true;
            }
            return false;
        }
        stats[1]++;
        j=choose(p,previous,wp,false);
        if(j<0)return finish(col,p,false);
        for(U m=p[j];m;m&=m-1){
            p[j]=m&-m;
            if(differences(col,p))return true;
        }
        return false;
    }

    bool replay(){
        if(!setup(true))return false;
        Domains neg;
        neg.fill(full);
        array<U,64> digits;
        digits.fill(full);
        digits[0]=one(n+1)-1;
        if(previous)neg[max_element(wp,wp+n)-wp]=1;
        return explicit_digits(initial,neg,digits);
    }

    // A bit in neg[a] stands for -pi(a). An actual row r requires
    // k[t] in r+neg[a]. Intersect those digits, then project back.
    // Relax the existing row assignments and translate one letter to
    // zero at a time. A local contradiction suffices to reject. No
    // relative placements are frozen.
    bool test_origins(const Domains &col){
        for(U qs=previous;qs;qs&=qs-1){
            int root=idx(qs);
            if(wp[root]<2)continue;
            Domains allowed;
            allowed.fill(full^1u);allowed[root]=1;
            bool change=true;
            while(change){
                change=false;
                for(const auto &e:clocks){
                    if(e.a==e.b)continue;
                    if(allowed[e.a]==(full^1u)&&allowed[e.b]==(full^1u))continue;
                    U a=0,b=0;
                    for(auto o:e.choices)if((col[e.i]&one(o.u))&&(col[e.j]&one(o.v))){
                        U digits=rotate(allowed[e.a],o.r)&rotate(allowed[e.b],o.s);
                        a|=rotate(digits,-o.r);
                        b|=rotate(digits,-o.s);
                    }
                    if(!keep(allowed[e.a],a,change)||!keep(allowed[e.b],b,change))return false;
                }
                if(!prune(allowed,previous,change))return false;
            }
        }
        return true;
    }

    bool explicit_digits(Domains col,Domains neg,array<U,64> digits){
        if((++stats[2]%512)==0 && clock()>limit)throw Limit{};
        bool change=true;
        while(change){
            change=false;
            for(int z=common-1;z>=0;z--){
                const auto &e=clocks[z];
                U a=0,b=0,i=0,j=0,k=0;
                for(auto o:e.choices){
                    if(!(one(o.v)&col[e.j]) || !(one(o.u)&col[e.i]))continue;
                    U vals=z?digits[z]&rotate(neg[e.a],o.r)&rotate(neg[e.b],o.s)
                            :digits[z]&one(o.r);
                    if(!vals)continue;
                    if(z){a|=rotate(vals,-o.r); b|=rotate(vals,-o.s);}
                    i|=one(o.u); j|=one(o.v); k|=vals;
                }
                if(!keep(digits[z],k,change)||!keep(col[e.j],j,change)||!keep(col[e.i],i,change))return false;
                if(z && (!keep(neg[e.b],b,change)||!keep(neg[e.a],a,change)))return false;
            }
            if(!prune(neg,previous,change)||!prune(col,letters,change))return false;
        }
        if(!possible(col,letters)||!possible(neg,previous)||!test_origins(col))return false;
        int i=choose(col,letters,wc,true);
        int a=choose(neg,previous,wp,true);
        if(i<0)stats[3]++;
        if(i<0 && a<0)return finish(col,neg,true);
        U &d=(a<0 || (i>=0 && pop(col[i])<=pop(neg[a])))?col[i]:neg[a];
        for(U m=d;m;){
            d=one(31-__builtin_clz(m)); m^=d;
            if(explicit_digits(col,neg,digits))return true;
        }
        return false;
    }
};

extern "C" int clocks(int n,int width,int na,int nb,const Byte *a,const Byte *b,
                      const Byte *ya,const Byte *yb,const int8_t *D,const Byte *Q,
                      const Byte *C,int *sol,int64_t *stats,double seconds,int required,int value){
    double limit=clock()+seconds*CLOCKS_PER_SEC;
    assert(n>=2 && n<=MAX && na<=64 && nb<=64);
    auto run=[&](bool replay){
        Solver t{};
        t.required=required;t.value=value;
        t.limit=limit;t.n=n;t.m=width;t.len[0]=na;t.len[1]=nb;
        t.x[0]=a;t.x[1]=b;t.y[0]=ya;t.y[1]=yb;
        t.D=D;t.Q=Q;t.C=C;t.out=sol+128*replay;t.stats=stats;
        return replay?t.replay():t.primary();
    };
    try {
        bool first=run(false),second=run(true);
        assert(first==second);
        return first;
    } catch (Limit&) {return -1;}
}
