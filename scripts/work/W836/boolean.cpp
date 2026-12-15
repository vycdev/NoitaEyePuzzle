// W836. Exactly-one Boolean groups R[history,*], P[x,*] and P[*,u].
// Bit i denotes a Boolean still possible. Singleton groups assert that literal.
// At a constrained edge e the linked parent disjunction H[e,x] has literals
// R[parent,a] that print the observed rank via x. For each x,u impose
//   P[x,u] -> (H[e,x] <-> R[child,u])
// where the child indexes its one-hot group in row-minus-digit coordinates.
// Implement the clauses in groups rather than adding one object per clause.
#include "common.h"

struct Group {
    Mask base=0;
    int parent=-1, k=0, rank=-1;
    int8_t x[31]{};
    Mask H[30]{};
    vector<int> out;
    int emits=0;
};
struct Unit {
    // At an open edge the positive literal at one end restricts P or its transpose.
    int16_t edge;
    int16_t which;
};
struct State {
    int8_t v[60];
    Mask freeX,freeU;
    int m=0, layer=0;
    Unit q[1500];
};
struct Choice {
    int id=-1, size=32;
    Mask dom=0;
    void add(int v,Mask m) {
        int n=countbits(m);
        if(n<size){id=v;dom=m;size=n;}
    }
};
struct Boolean {
    Input& d;
    int A,n,width;
    struct Eq { int p, i; Mask h; };
    vector<Eq> pairs[900];
    vector<Group> g;
    vector<int> forks,trail;
    vector<int8_t> yes;
    vector<Mask> tab,stack;
    Mask* block(int id){return tab.data()+id*width;}
    Mask* alive(int l){return stack.data()+l*width;}
    explicit Boolean(Input& in):d(in),A(d.A){}

    bool setup(){
        // Intern histories directly by entire prefix, independent of route A.
        map<vector<int>,int> ids;
        for(int p=0;p<int(d.Y.size());++p) {
            vector<int> h;
            int up=-1;
            for(int t=0;t<int(d.Y[p].size());++t){
                int y=d.Y[p][t], k=d.K[p][t];
                auto [it,newvar]=ids.emplace(h,int(g.size()));
                int i=it->second;
                if(newvar){
                    g.emplace_back();
                    Group& z=g[i];
                    z.base=bit(A+(i==0))-1;
                    if(!i && d.first>=0) z.base=bit(d.first);
                    z.k=k;
                    if(i && k!=A){
                        z.parent=up;
                        z.rank=h.back();
                        g[up].out.push_back(i);
                    }
                }
                Group& z=g[i];assert(z.k==k);
                ++z.emits;
                for(Mask a=z.base;a;a&=a-1)
                    if(d.D[i?(low(a)+k)%A:low(a)][y]<0) z.base^=a&-a;
                if(!z.base) return false;
                h.push_back(y);
                up=i;
            }
        }
        n=g.size();assert(n<1500);
        // Keep even released rows that have no links as nonempty one-hot
        // groups. They can be existentially completed by any surviving bit.
        vector<int> move(n,-1);
        vector<Group> keep;
        for(int i=0;i<n;++i) if(!i || g[i].parent>=0 || !g[i].out.empty()){
            move[i]=keep.size();keep.push_back(g[i]);
        }
        g.swap(keep);n=g.size();
        width=(n+15)/16*16;
        stack.resize((A+1)*width,3);
        tab.resize(A*A*width,~Mask(0));
        yes.assign(n,-1);
        for(int i=0;i<n;++i){
            auto& e=g[i];
            alive(0)[i]=e.base;
            for(int& v:e.out) v=move[v];
            if(!i || e.emits>1) forks.push_back(i);
            if(e.parent<0)continue;
            int p=e.parent=move[e.parent];
            for(Mask f=g[p].base;f;f&=f-1){
                int r=low(f),x=d.D[p?(r+g[p].k)%A:r][e.rank];
                assert(x>=0);
                e.x[r]=x;
                e.H[x]|=bit(r);
            }
            for(int x=0;x<A;x++)if(e.H[x])support[x].push_back({p,i,e.H[x]});
            for(Mask v=e.base;v;v&=v-1)support[A+low(v)].push_back({i,p,v&-v});
            // Compile binary implications when one side never occurs.
            for(int x=0;x<A;x++) for(int u=0;u<A;u++){
                Mask* b=block(x*A+u);
                if(e.H[x] && (e.base&bit(u)))pairs[x*A+u].push_back({p,i,e.H[x]});
                if(!e.H[x]) b[i]&=~bit(u);
                if(!(e.base&bit(u))) b[p]&=~e.H[x];
            }
        }
        return true;
    }

    bool unit(State& s,int i,int a){
        if(yes[i]>=0)return yes[i]==a;
        yes[i]=a;trail.push_back(i);
        if(g[i].parent>=0 && yes[g[i].parent]<0)s.q[s.m++]={int16_t(i),int16_t(a+A)};
        for(int j:g[i].out)if(yes[j]<0)s.q[s.m++]={int16_t(j),int16_t(g[j].x[a])};
        assert(s.m<1500);
        return true;
    }
    bool assertP(State& s,int x,int u){
        if(s.v[x]>=0)return s.v[x]==u;
        if(s.v[A+u]>=0)return false;
        s.freeX^=bit(x);s.freeU^=bit(u);
        s.v[x]=u;s.v[A+u]=x;
        Mask *a=alive(s.layer++),*b=alive(s.layer),*c=block(x*A+u);
        for(int j=0;j<width;j+=16){
            Mask check=0;
            for(int i=0;i<16;++i){
                Mask old=a[j+i],m=old&c[j+i];
                b[j+i]=m;
                check|=(old!=m && single(m))?bit(i):0;
            }
            while(check){
                int i=j+low(check);check&=check-1;
                if(!b[i] || !unit(s,i,low(b[i])))return false;
            }
        }
        return true;
    }
    inline Mask letters(int i,Mask f){
        Mask r=0;
        for(;f;f&=f-1)r|=bit(g[i].x[low(f)]);
        return r;
    }
    // A P column or row required by several unit R groups must serve all.
    // Test positive R candidates at the other end against their *other*
    // incident clauses too, even when those neighbours are not fixed.
    // Resolve a small at-least-one P clause against binary implications.
    // A row value contradicted by EVERY remaining literal can be deleted.
    // New unit R groups immediately supply restrictions on all incident edges.
    bool resolve(State& s,Mask *z,int v,Mask m,bool &changed){
        Mask* permit[4]; int n=0;
        for(;m;m&=m-1)permit[n++]=block(v<A?A*v+low(m):A*low(m)+v-A);
        if(n<2 || n>4)return true;
        Mask *a=permit[0],*b=permit[1],*c=n>=3?permit[2]:a,*e=n==4?permit[3]:b;
        for(int j=0;j<width;j+=16){
            Mask check=0;
            for(int i=0;i<16;++i){
                Mask old=z[j+i],u=old&(a[j+i]|b[j+i]|c[j+i]|e[j+i]);
                z[j+i]=u;
                check|=(old!=u && single(u))?bit(i):0;
            }
            while(check){
                int i=j+low(check);check&=check-1;
                if(!z[i] || !unit(s,i,low(z[i])))return false;
                changed=true;
            }
        }
        return true;
    }
    // Resolve the remaining equivalences for all positive P literals,
    // including pairs of histories where neither row is fixed yet.
    bool sweep(State& s, Mask *z,bool &again){
        for(Mask t=(bit(A)-1)^s.freeX;t;t&=t-1){
            int x=low(t),u=s.v[x];
            for(auto& eq:pairs[x*A+u]){
                int p=eq.p,i=eq.i;
                Mask m=z[p]&eq.h,b=z[i]&bit(u);
                if(bool(m)==bool(b))continue;
                int j=m?p:i;
                Mask v=z[j]^=(m|b);
                if(single(v)){
                    if(!v || !unit(s,j,low(v)))return false;
                    again=true;
                }
            }
        }
        return true;
    }
    struct Occ { int parent,child; Mask parentBits; };
    vector<Occ> support[60];
    bool project(State& s,Mask* z,int v,Mask m,bool &again){
        for(auto& o:support[v]){
            int p=o.parent,j=o.child;
            if(v<A){
                if(!(z[p]&o.parentBits) || (z[j]&m))continue;
                z[p]&=~o.parentBits;
            }else{
                if(!(z[p]&o.parentBits))continue;
                Mask f=m;
                for(;f;f&=f-1)if(g[p].H[low(f)]&z[j])break;
                if(f)continue;
                z[p]&=~o.parentBits;
            }
            if(single(z[p])){
                if(!z[p] || !unit(s,p,low(z[p])))return false;
                again=true;
            }
        }
        return true;
    }
    bool propagate(State& s,Choice& best){
        Mask resolved[60]={};
        // Save temporary implied negatives locally. A child keeps the unit
        // literals and regenerates any needed non-unit consequences.
        Mask local[1504];
        int prev=-1;
        Mask D[60];

        for(;;){
            Mask* z=alive(s.layer);
            if(prev>=0){
                if(prev!=s.layer){
                    for(int j=0;j<width;j+=16){
                        Mask check=0;
                        for(int i=j;i<j+16;i++){
                            Mask old=local[i],u=old&z[i];
                            local[i]=u;
                            check|=(old!=u && single(u))?bit(i-j):0;
                        }
                        while(check){
                            int i=j+low(check);check&=check-1;
                            if(!local[i] || !unit(s,i,low(local[i])))return false;
                        }
                    }
                    prev=s.layer;
                }
                z=local;
            }
            Mask X=0,U=0;
            bool again=false;
            for(int h=0;h<s.m;){
                int i=s.q[h].edge,v=s.q[h].which,p=g[i].parent;
                if(yes[i]>=0 && yes[p]>=0){
                    s.q[h]=s.q[--s.m];
                    int x=g[i].x[yes[p]],u=yes[i];
                    if(s.v[x]<0){
                        if(!assertP(s,x,u))return false;
                        again=true;break;
                    }
                    if(s.v[x]!=u)return false;
                    continue;
                }
                if(v<A){
                    if(s.v[v]>=0){
                        if(!(z[i]&bit(s.v[v])) || !unit(s,i,s.v[v]))return false;
                        again=true;break;
                    }
                    Mask r=z[i]&((X&bit(v))?D[v]:s.freeU);
                    if(!r)return false;
                    X|=bit(v);D[v]=r;
                }else {
                    if(s.v[v]>=0){
                        Mask m=z[p]&g[i].H[s.v[v]];
                        if(!m)return false;
                        if(single(m)){
                            if(!unit(s,p,low(m)))return false;
                            again=true;break;
                        }
                    }else{
                        Mask m=letters(i,z[p])&((U&bit(v-A))?D[v]:s.freeX);
                        if(!m)return false;
                        U|=bit(v-A);D[v]=m;
                    }
                }
                ++h;
            }
            if(again)continue;
            best=Choice{};
            for(Mask f=X;f;f&=f-1){
                int x=low(f);
                Mask m=D[x];
                for(Mask a=m&U;a;a&=a-1)
                    if(!(D[low(a)+A]&bit(x)))m^=a&-a;
                if(!m)return false;
                D[x]=m;
                best.add(x,m);
            }
            for(Mask f=U;f;f&=f-1){
                int u=low(f);
                Mask m=D[u+A];
                for(Mask a=m&X;a;a&=a-1)
                    if(!(D[low(a)]&bit(u)))m^=a&-a;
                if(!m)return false;
                D[u+A]=m;
                best.add(u+A,m);
            }
            if(best.size>1) {
                for(int h=0;h<s.m;++h){
                    int i=s.q[h].edge,v=s.q[h].which,p=g[i].parent;
                    int j=v<A?i:p;
                    Mask opt=0;
                    if(v<A)opt=D[v];
                    else if(s.v[v]>=0)opt=z[p]&g[i].H[s.v[v]];
                    else{
                        for(Mask f=D[v];f;f&=f-1)opt|=g[i].H[low(f)];
                        opt&=z[p];
                    }
                    Mask keep=0;
                    for(Mask f=opt;f;f&=f-1){
                        int a=low(f);
                        if(v>=A && g[j].parent>=0){
                            int up=g[j].parent;
                            Mask ps=yes[up]<0?z[up]:bit(yes[up]);
                            if(s.v[A+a]>=0){if(!(g[j].H[s.v[A+a]]&ps))continue;}
                            else if(!(letters(j,ps)&((U&bit(a))?D[A+a]:s.freeX)))continue;
                        }
                        bool ok=true;
                        for(int q:g[j].out)if(q!=i){
                            int x=g[q].x[a];
                            Mask m=s.v[x]>=0?bit(s.v[x]):(X&bit(x))?D[x]:s.freeU;
                            if(!(m&(yes[q]<0?z[q]:bit(yes[q])))){ok=false;break;}
                        }
                        if(ok)keep|=bit(a);
                    }
                    if(!keep)return false;
                    if(v<A){
                        D[v]&=keep;
                        if(!D[v])return false;
                        best.add(v,D[v]);
                    }else{
                        if(s.v[v]<0){
                            D[v]&=letters(i,keep);
                            if(!D[v])return false;
                            best.add(v,D[v]);
                        }
                        best.add(2*A+j,keep);
                    }
                }
            }
            if(best.size==1){
                int v=best.id,a=low(best.dom);
                ++d.extra;
                if(!choose(s,v,a))return false;
                continue;
            }
            if(best.size<=8){
                if(prev!=s.layer){
                    memcpy(local,z,sizeof(Mask)*width);
                    z=local;
                    if(prev>=0)memset(resolved,0,sizeof(resolved));
                    prev=s.layer;
                }
                for(Mask t=X;t;t&=t-1){
                    int x=low(t);
                    if(countbits(D[x])<=4 && D[x]!=resolved[x]){
                        if(!resolve(s,z,x,D[x],again))return false;
                        resolved[x]=D[x];
                    }
                }
                for(Mask t=U;t;t&=t-1){
                    int v=low(t)+A;
                    if(countbits(D[v])<=4 && D[v]!=resolved[v]){
                        if(!resolve(s,z,v,D[v],again))return false;
                        resolved[v]=D[v];
                    }
                }
                if(!again)for(Mask m=X;m;m&=m-1){
                    int x=low(m);
                    if(!project(s,z,x,D[x],again))return false;
                }
                if(!again)for(Mask m=U;m;m&=m-1){
                    int v=A+low(m);
                    if(!project(s,z,v,D[v],again))return false;
                }
                if(!again && !sweep(s,z,again))return false;
                if(again)continue;
            }
            for(int i:forks)if(yes[i]<0)best.add(2*A+i,z[i]);
            if(best.id<0){
                for(int i=0;i<n;i++)if(yes[i]<0)best.add(2*A+i,z[i]);
            }
            return true;
        }
    }
    bool choose(State& s,int v,int a){
        return v<A?assertP(s,v,a):v<2*A?assertP(s,a,v-A):unit(s,v-2*A,a);
    }
    bool dfs(State& s){
        if((++d.nodes&127)==0)d.check();
        Choice c;
        if(!propagate(s,c)){++d.conflicts;return false;}
        d.depth=max(d.depth,s.layer);
        if(c.id<0){
            assert(trail.size()==g.size());
            d.row=yes[0];
            for(Mask f=s.freeX;f;f&=f-1){
                s.v[low(f)]=low(s.freeU); s.freeU&=s.freeU-1;
            }
            d.result.assign(s.v,s.v+A);return true;
        }
        const bool root=d.branches==0 && getenv("W836_STATS");
        if(root)cerr<<"root "<<c.size<<"\n";
        d.branch();
        size_t mark=trail.size();
        for(Mask f=c.dom;f;f&=f-1){
            State t;
            t.layer=s.layer;t.freeX=s.freeX;t.freeU=s.freeU;t.m=s.m;
            memcpy(t.v,s.v,sizeof(s.v));memcpy(t.q,s.q,s.m*sizeof(Unit));
            if(choose(t,c.id,low(f)) && dfs(t))return true;
            while(trail.size()>mark){yes[trail.back()]=-1;trail.pop_back();}
            if(root)cerr<<"closed "<<d.branches<<"\n";
        }
        return false;
    }
    bool solve(){
        if(!setup())return false;
        State s{};
        memset(s.v,-1,sizeof(s.v));s.freeX=s.freeU=bit(A)-1;
        for(int j=0;j<n;++j)if(single(g[j].base))unit(s,j,low(g[j].base));
        for(auto [x,u]:d.fixed)if(!assertP(s,x,u))return false;
        return dfs(s);
    }
};
int main(){return run<Boolean>();}
