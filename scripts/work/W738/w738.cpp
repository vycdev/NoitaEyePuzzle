// W738: two selector tables with letter grouping (exact necessary conditions).
// Model: T(y[t]) = k[t] + H_{P(y[t-lag])}(y[t-3+lag]) over GF(q), t>=2, k common to all panels.
// Ranks are grouped into letters (q=2: 41 pairs, tags {0,1}; q=3: 26 triples + one quartet with
// all three tags, one repeated). P,H0,H1 are functions of the letter.
// Branch on P by rank; at every node take the closure of sound rules (see WORK_W738.md).
// Two traversals: primary (clock key eliminated by differencing, functional span test) and
// audit (explicit clock-key columns, reversed rank order, row-insertion rank test).
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <ctime>
#include <vector>
#include <algorithm>
#include <string>
using namespace std;
typedef uint64_t u64;

static int Qg; static int LIM2=18, LIM3=11;
template<int W> struct Vec {
    u64 p[W], n[W];
};
template<int Q,int W> struct G {
    typedef Vec<W> V;
    static void zero(V &a){ memset(&a,0,sizeof a); }
    static bool isz(const V &a){ for(int i=0;i<W;i++) if(a.p[i]|(Q==3?a.n[i]:0)) return false; return true; }
    static bool eq(const V &a,const V &b){ for(int i=0;i<W;i++){ if(a.p[i]!=b.p[i]) return false; if(Q==3 && a.n[i]!=b.n[i]) return false;} return true; }
    static void addto(V &a,const V &b){
        for(int i=0;i<W;i++){
            if(Q==2){ a.p[i]^=b.p[i]; }
            else{
                u64 u=~(a.p[i]|a.n[i]), v=~(b.p[i]|b.n[i]);
                u64 x=(a.p[i]&v)|(b.p[i]&u)|(a.n[i]&b.n[i]);
                u64 y=(a.n[i]&v)|(b.n[i]&u)|(a.p[i]&b.p[i]);
                a.p[i]=x; a.n[i]=y;
            }
        }
    }
    static void neg(V &a){ if(Q==3) for(int i=0;i<W;i++){ u64 t=a.p[i]; a.p[i]=a.n[i]; a.n[i]=t; } }
    static void subfrom(V &a,const V &b){ V c=b; neg(c); addto(a,c); }
    static void addc(V &a,const V &b,int c){ // a += c*b
        if(c==0) return; V t=b; if(c==2) neg(t); addto(a,t);
    }
    static int coef(const V &a,int i){
        u64 m=1ULL<<(i&63); int w=i>>6;
        if(a.p[w]&m) return 1; if(Q==3 && (a.n[w]&m)) return 2; return 0;
    }
    static void setc(V &a,int i,int c){ // add c at i
        V t; zero(t); u64 m=1ULL<<(i&63); int w=i>>6;
        c%=Q; if(c<0)c+=Q; if(!c) return;
        if(c==1) t.p[w]=m; else t.n[w]=m;
        addto(a,t);
    }
    static int high(const V &a){
        for(int w=W-1;w>=0;w--){ u64 z=a.p[w]|(Q==3?a.n[w]:0); if(z) return 64*w+63-__builtin_clzll(z); }
        return -1;
    }
};

struct Ev { int clk,tag,sel,oth; };

template<int Q,int W> struct Solver {
    typedef Vec<W> V; typedef G<Q,W> g;
    int m,nt,ncol,audit;
    long long cap; double deadline;
    vector<Ev> bysel[82];
    vector<int> order;
    vector<int> fixedP;
    // column maps
    int cONE;
    int cT(int r) const { return audit? 1+(m-1-r) : 1+r; }
    int cH(int b,int r) const { return audit? 1+m+b*m+(m-1-r) : 1+m+b*m+r; }
    int cK(int t) const { return 1+3*m+t; }
    struct State {
        vector<V> piv; vector<char> has; signed char P[82]; vector<int> refT, refH; int n0dec; bool finalrows;
    };
    vector<State> stack;
    long long nodes=0, closed=0, leaves=0, leafopen=0, leafunknown=0; int deepest=0;
    u64 digest=0;
    long long reasons[8]={0};
    bool capped=false;
    vector<V> vals; vector<int> fidx; int F;
    Solver(int q,int m0,int nt0,const vector<Ev>&evs,int aud,long long cap0,double secs,const vector<int>&fx):
        m(m0),nt(nt0),audit(aud),cap(cap0),fixedP(fx){
        deadline=double(clock())/CLOCKS_PER_SEC+secs;
        cONE=0; ncol = audit? 1+3*m+nt : 1+3*m;
        if(ncol>64*W){ fprintf(stderr,"too many columns\n"); exit(2); }
        for(auto &e:evs) bysel[e.sel].push_back(e);
        if(audit) for(int i=0;i<m;i++) reverse(bysel[i].begin(),bysel[i].end());
        for(int i=0;i<m;i++) order.push_back(i);
        // same branching order in both traversals: descending selector frequency, ties by rank
        stable_sort(order.begin(),order.end(),[&](int a,int b){return bysel[a].size()>bysel[b].size();});
        vals.resize(ncol); fidx.resize(ncol);
        stack.resize(m+2);
        for(auto &s:stack){ s.piv.resize(ncol); s.has.assign(ncol,0); s.refT.assign(nt,-1); s.refH.assign(nt,-1); }
    }
    // insert row into echelon (pivot = highest column, normalized to +1)
    bool insert(State &S,V r){
        while(true){
            int c=g::high(r); if(c<0) return false;
            if(!S.has[c]){ if(g::coef(r,c)==2) g::neg(r); S.piv[c]=r; S.has[c]=1; return true; }
            int cc=g::coef(r,c); if(cc==1) g::subfrom(r,S.piv[c]); else g::addto(r,S.piv[c]);
        }
    }
    bool decide(State &S,int s,int b){ // returns true if changed
        if(S.P[s]>=0) return false;
        S.P[s]=b; if(b==0) S.n0dec++;
        for(auto &e:bysel[s]){
            int hc=cH(b,e.oth);
            V r; g::zero(r);
            if(audit){ g::setc(r,cT(e.tag),1); g::setc(r,cK(e.clk),-1); g::setc(r,hc,-1); insert(S,r); }
            else{
                if(S.refT[e.clk]<0){ S.refT[e.clk]=cT(e.tag); S.refH[e.clk]=hc; continue; }
                g::setc(r,cT(e.tag),1); g::setc(r,hc,-1); g::setc(r,S.refT[e.clk],-1); g::setc(r,S.refH[e.clk],1);
                insert(S,r);
            }
        }
        return true;
    }
    void computeVals(State &S){
        F=0; for(int c=0;c<ncol;c++) if(!S.has[c]) fidx[c]=F++;
        for(int c=0;c<ncol;c++){
            V &v=vals[c]; g::zero(v);
            if(!S.has[c]){ g::setc(v,fidx[c],1); continue; }
            const V &r=S.piv[c];
            for(int w=0;w<W;w++){
                u64 z=r.p[w]|(Q==3?r.n[w]:0);
                while(z){ int b=__builtin_ctzll(z); z&=z-1; int j=64*w+b; if(j==c) continue;
                    int cj=g::coef(r,j); g::addc(v,vals[j],(Q-cj)%Q); }
            }
        }
    }
    // primary span test: is e in span{a,b,c}?
    bool inspan(const V &a,const V &b,const V &c,const V &e){
        V bs[3]; int hp[3]; int k=0; V in[3]={a,b,c};
        for(int i=0;i<3;i++){
            V x=in[i];
            for(int j=0;j<k;j++){ int cc=g::coef(x,hp[j]); if(cc) g::addc(x,bs[j],(Q-cc)%Q); }
            if(g::isz(x)) continue;
            int h=g::high(x); if(g::coef(x,h)==2) g::neg(x);
            for(int j=0;j<k;j++){ int cc=g::coef(bs[j],h); if(cc) g::addc(bs[j],x,(Q-cc)%Q); }
            bs[k]=x; hp[k]=h; k++;
        }
        V x=e;
        for(int j=0;j<k;j++){ int cc=g::coef(x,hp[j]); if(cc) g::addc(x,bs[j],(Q-cc)%Q); }
        return g::isz(x);
    }
    // audit test: does adding rows {H0a-H0b, H1a-H1b, Tb-Ta-d*ONE} force ONE=0 ?
    bool forcesONE(State &S,int a,int b,int d){
        V rows[3]; for(int i=0;i<3;i++) g::zero(rows[i]);
        g::setc(rows[0],cH(0,a),1); g::setc(rows[0],cH(0,b),-1);
        g::setc(rows[1],cH(1,a),1); g::setc(rows[1],cH(1,b),-1);
        g::setc(rows[2],cT(b),1); g::setc(rows[2],cT(a),-1); g::setc(rows[2],cONE,-d);
        V lp[3]; int lh[3]; int k=0;
        for(int i=0;i<3;i++){
            V r=rows[i];
            while(true){
                int c=g::high(r); if(c<0) break;
                int cc=g::coef(r,c);
                if(S.has[c]){ g::addc(r,S.piv[c],(Q-cc)%Q); continue; }
                int j; for(j=0;j<k;j++) if(lh[j]==c) break;
                if(j<k){ g::addc(r,lp[j],(Q-cc)%Q); continue; }
                if(cc==2) g::neg(r); lp[k]=r; lh[k]=c; k++;
                if(c==cONE) return true;
                break;
            }
        }
        return false;
    }
    // candidates of a with tag difference d (T(b)-T(a)=d)
    bool cand(State &S,int a,int b,int d){
        if(a==b) return false;
        if(S.P[a]>=0 && S.P[b]>=0 && S.P[a]!=S.P[b]) return false;
        if(audit) return !forcesONE(S,a,b,d);
        V u=vals[cH(0,a)]; g::subfrom(u,vals[cH(0,b)]);
        V w=vals[cH(1,a)]; g::subfrom(w,vals[cH(1,b)]);
        V x=vals[cT(b)]; g::subfrom(x,vals[cT(a)]); g::addc(x,vals[cONE],(Q-d)%Q);
        return !inspan(u,w,x,vals[cONE]);
    }
    int closure(State &S){ // 0 ok, >0 prune reason
        while(true){
            if(S.has[cONE]) return 1;
            if(!audit) computeVals(S);
            // rule 1: oversized forced-equal T class
            int capc=(Q==2)?m/2:(m+2)/3;
            {
                if(!audit){
                    vector<int> cnt(m,0); vector<int> rep(m,-1);
                    for(int a=0;a<m;a++){ int j; for(j=0;j<a;j++) if(rep[j]==j && g::eq(vals[cT(a)],vals[cT(j)])) break;
                        if(j<a){ rep[a]=j; if(++cnt[j]>capc) return 2; } else { rep[a]=a; cnt[a]=1; } }
                }else{
                    // audit: T(a)-T(b) forced 0 iff row e_Ta - e_Tb is in row space
                    vector<int> rep(m,-1), cnt(m,0);
                    for(int a=0;a<m;a++){ int j; for(j=0;j<a;j++) if(rep[j]==j){
                            V r; g::zero(r); g::setc(r,cT(a),1); g::setc(r,cT(j),-1);
                            while(true){ int c=g::high(r); if(c<0) break; if(!S.has[c]) break; int cc=g::coef(r,c); g::addc(r,S.piv[c],(Q-cc)%Q); }
                            if(g::isz(r)) break; }
                        if(j<a){ rep[a]=j; if(++cnt[j]>capc) return 2; } else { rep[a]=a; cnt[a]=1; } }
                }
            }
            // rule 3/4: partner test and forcing
            vector<pair<int,int>> forceP; vector<V> newrows;
            for(int a=0;a<m;a++){
                int nd = (Q==2)?1:2;
                vector<int> C[3];
                for(int d=1; d<=nd; d++) for(int b=0;b<m;b++) if(cand(S,a,b,d)) C[d].push_back(b);
                if(Q==2){ if(C[1].empty()) return 3; }
                else{
                    if(C[1].empty()||C[2].empty()) return 3;
                    if(C[1].size()==1 && C[2].size()==1 && C[1][0]==C[2][0]) return 3;
                }
                for(int d=1; d<=nd; d++){
                    if(C[d].size()==1){
                        int b=C[d][0];
                        V r0,r1,r2; g::zero(r0); g::zero(r1); g::zero(r2);
                        g::setc(r0,cH(0,a),1); g::setc(r0,cH(0,b),-1);
                        g::setc(r1,cH(1,a),1); g::setc(r1,cH(1,b),-1);
                        g::setc(r2,cT(b),1); g::setc(r2,cT(a),-1); g::setc(r2,cONE,-d);
                        newrows.push_back(r0); newrows.push_back(r1); newrows.push_back(r2);
                        if(S.P[a]>=0 && S.P[b]<0) forceP.push_back({b,S.P[a]});
                        if(S.P[b]>=0 && S.P[a]<0) forceP.push_back({a,S.P[b]});
                    }
                    if(S.P[a]<0){
                        int v=-2; for(int b:C[d]){ if(S.P[b]<0){v=-3;break;} if(v==-2) v=S.P[b]; else if(v!=S.P[b]){v=-3;break;} }
                        if(v>=0) forceP.push_back({a,v});
                    }
                }
            }
            bool changed=false;
            for(auto &r:newrows) if(insert(S,r)) changed=true;
            for(auto &f:forceP){
                int s=f.first,b=f.second;
                if(S.P[s]>=0){ if(S.P[s]!=b) return 4; continue; }
                if(!fixedP.empty() && fixedP[s]>=0 && fixedP[s]!=b) return 7; // planted path would be cut
                decide(S,s,b); changed=true;
            }
            // rule 5: all decided
            bool all=true; for(int i=0;i<m;i++) if(S.P[i]<0){all=false;break;}
            if(all && !S.finalrows){
                int n0=S.n0dec;
                if(Q==2){
                    if(n0%2) return 5;
                    V a,b,c; g::zero(a); g::zero(b); g::zero(c);
                    for(int i=0;i<m;i++) if(S.P[i]==0){ g::setc(a,cH(0,i),1); g::setc(b,cH(1,i),1); g::setc(c,cT(i),1); }
                    g::setc(c,cONE,-((n0/2)%2));
                    if(insert(S,a)) changed=true; if(insert(S,b)) changed=true; if(insert(S,c)) changed=true;
                }else{
                    if(n0%3==2) return 5;
                }
                S.finalrows=true; changed=true;
            }
            if(!changed) return 0;
        }
    }
    // exact leaf decision by enumeration (small dimension only). 1 feasible, 0 infeasible, -1 unknown
    int leafExact(State &S){
        // compute vals with primary-style functionals (works for both: columns T/H only)
        computeVals(S);
        // coordinates that matter: ONE, T, H0, H1 ; restrict to free coords appearing in them
        vector<int> cols; cols.push_back(cONE);
        for(int r=0;r<m;r++){ cols.push_back(cT(r)); cols.push_back(cH(0,r)); cols.push_back(cH(1,r)); }
        // basis of span of these functionals
        vector<V> bs; vector<int> hp;
        for(int c:cols){ V x=vals[c];
            for(size_t j=0;j<bs.size();j++){ int cc=g::coef(x,hp[j]); if(cc) g::addc(x,bs[j],(Q-cc)%Q); }
            if(g::isz(x)) continue; int h=g::high(x); if(g::coef(x,h)==2) g::neg(x);
            for(size_t j=0;j<bs.size();j++){ int cc=g::coef(bs[j],h); if(cc) g::addc(bs[j],x,(Q-cc)%Q); }
            bs.push_back(x); hp.push_back(h); }
        int d=bs.size();
        int lim = Q==2?LIM2:LIM3;
        if(d>lim) return -1;
        // enumerate assignments to the d pivot coordinates hp (others 0): each functional is determined by its
        // coefficients at hp after reduction; evaluate via full functional dot with assignment on hp only.
        // Since any functional in the span is a combination of bs, and bs are reduced at hp, the value of a
        // functional f at the point "free coords hp[j]=x_j, others 0" covers every value pattern of the span.
        long long total=1; for(int i=0;i<d;i++) total*=Q;
        vector<int> x(d,0);
        auto val=[&](int c){ int s=0; for(int j=0;j<d;j++) if(x[j]) s+=g::coef(vals[c],hp[j])*x[j]; return s%Q; };
        for(long long it=0;it<total;it++){
            long long t=it; for(int j=0;j<d;j++){ x[j]=t%Q; t/=Q; }
            if(val(cONE)!=1) continue;
            // profile classes
            vector<int> key(m), tg(m);
            for(int r=0;r<m;r++){ key[r]=S.P[r]*Q*Q+val(cH(0,r))*Q+val(cH(1,r)); tg[r]=val(cT(r)); }
            int cnt[2*9][3]; memset(cnt,0,sizeof cnt);
            for(int r=0;r<m;r++) cnt[key[r]][tg[r]]++;
            bool ok=true; int extra=0;
            for(int k=0;k<2*Q*Q && ok;k++){
                int mn=min(cnt[k][0],cnt[k][1]), mx=max(cnt[k][0],cnt[k][1]);
                if(Q==3){ mn=min(mn,cnt[k][2]); mx=max(mx,cnt[k][2]); }
                if(mx==mn) continue;
                if(Q==2){ ok=false; break; }
                // one class (n+1,n,n), n>=1
                int s=cnt[k][0]+cnt[k][1]+cnt[k][2];
                if(mx==mn+1 && s==3*mn+1 && mn>=1){ extra++; if(extra>1) ok=false; }
                else ok=false;
            }
            if(ok && (Q==2 || extra==1)) return 1;
        }
        return 0;
    }
    bool traverse(int level){
        if(nodes>=cap) throw 1;
        if(!(nodes%1024) && double(clock())/CLOCKS_PER_SEC>deadline) throw 2;
        ++nodes; deepest=max(deepest,level);
        State &S=stack[level];
        int why=closure(S);
        digest=digest*6364136223846793005ULL+2*level+(why?1:0)+16*why;
        if(why){ closed++; reasons[why]++; return true; }
        int i=-1; for(int k:order) if(S.P[k]<0){ i=k; break; }
        if(i<0){
            leaves++;
            int ex=leafExact(S);
            digest=digest*31+ (ex+2);
            if(ex==0){ return true; }
            if(ex==1){ leafopen++; return false; }
            leafunknown++; return true;
        }
        bool first = true; for(int k=0;k<m;k++) if(S.P[k]>=0){ first=false; break; }
        int lo=0, hi=first?1:2;
        if(!fixedP.empty() && fixedP[i]>=0){ lo=fixedP[i]; hi=lo+1; }
        for(int v=lo; v<hi; v++){
            State &T=stack[level+1];
            T.piv=S.piv; T.has=S.has; memcpy(T.P,S.P,sizeof S.P); T.refT=S.refT; T.refH=S.refH; T.n0dec=S.n0dec; T.finalrows=S.finalrows;
            decide(T,i,v);
            if(!traverse(level+1)) return false;
        }
        return true;
    }
    string run(){
        State &S=stack[0]; memset(S.P,-1,sizeof S.P); S.n0dec=0; S.finalrows=false;
        if(Q==2){ // rule 2: global sums
            V a,b,c; g::zero(a); g::zero(b); g::zero(c);
            for(int i=0;i<m;i++){ g::setc(a,cH(0,i),1); g::setc(b,cH(1,i),1); g::setc(c,cT(i),1); }
            g::setc(c,cONE,-((m/2)%2));
            insert(S,a); insert(S,b); insert(S,c);
        }
        string status;
        try{ bool r=traverse(0); status = r? (leafunknown? "unknown":"no") : "open"; }
        catch(int e){ status = e==1? "cap_nodes" : "cap_time"; capped=true; }
        char buf[512];
        snprintf(buf,sizeof buf,"{\"status\":\"%s\",\"nodes\":%lld,\"closed\":%lld,\"leaves\":%lld,\"leaf_open\":%lld,\"leaf_unknown\":%lld,\"depth\":%d,\"digest\":\"%llu\",\"reasons\":[%lld,%lld,%lld,%lld,%lld,%lld,%lld],\"audit\":%d}",
                 status.c_str(),nodes,closed,leaves,leafopen,leafunknown,deepest,(unsigned long long)digest,
                 reasons[1],reasons[2],reasons[3],reasons[4],reasons[5],reasons[6],reasons[7],audit);
        return buf;
    }
};

int main(int argc,char**argv){
    // stdin: q m nt nev audit cap secs nfixed [fixed...] then events clk tag sel oth
    int q,m,nt,nev,audit,nf; long long cap; double secs;
    if(scanf("%d %d %d %d %d %lld %lf %d",&q,&m,&nt,&nev,&audit,&cap,&secs,&nf)!=8) return 1;
    vector<int> fx(nf); for(int i=0;i<nf;i++) if(scanf("%d",&fx[i])!=1) return 1;
    vector<Ev> ev(nev); for(auto &e:ev) if(scanf("%d %d %d %d",&e.clk,&e.tag,&e.sel,&e.oth)!=4) return 1;
    string out;
    if(q==2){ if(!audit){ Solver<2,4> s(q,m,nt,ev,0,cap,secs,fx); out=s.run(); } else { Solver<2,6> s(q,m,nt,ev,1,cap,secs,fx); out=s.run(); } }
    else    { if(!audit){ Solver<3,4> s(q,m,nt,ev,0,cap,secs,fx); out=s.run(); } else { Solver<3,6> s(q,m,nt,ev,1,cap,secs,fx); out=s.run(); } }
    printf("%s\n",out.c_str());
    return 0;
}
