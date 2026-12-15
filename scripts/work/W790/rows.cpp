// Decision A. Trie of layer variables. A non-root layer is stored in image
// coordinates (actual row minus its digit). Its parent decodes a letter x.
// Every edge therefore has the form ("parent emits x") iff ("child is pi[x]").
#include "common.h"
struct Vertex {
    int up=-1, t=0, glyph=-1;
    vector<int> children;
    Mask base=0;              // legal layer alternatives
    int8_t letter[31]{};      // parent's row -> x for the edge to this vertex
    Mask rows[30]{};          // x -> possible rows at the parent
    Mask alphabet=0;
};
struct Work {
    Mask freeX,freeU;
    int8_t pi[30], inv[30];
    int n=0;
    int16_t edges[1500];
    int level=0; // number of bound entries
};
struct Pick {
    int v=-1;
    Mask dom=0;
    int size=32;
    void consider(int i,Mask m) {
        if(countbits(m)<size) {v=i;dom=m;size=countbits(m);}
    }
};
struct Rows {
    Input& d;
    int A, n, stride;
    Mask full;
    vector<Vertex> g;
    vector<int> anchors;
    vector<int8_t> chosen;
    vector<int> trail;
    vector<Mask> memory, filters;
    // A cached no-good is a subset of permutation entries that suffices
    // to kill one layer. Each slot contains an exact list, never a hash test.
    struct Reason { int n=0; int16_t pair[31]; };
    Reason memo[900]{};
    int cause[30];
    uint64_t learned=0;
    explicit Rows(Input &in):d(in),A(in.A),full(bit(A)-1) {}
    Mask* dom(int k) {return memory.data()+k*stride;}
    Mask* filter(int id) {return filters.data()+id*stride;}
    void build() {
        g.emplace_back();
        vector<map<int,int>> child(1);
        for(auto& ys:d.Y){
            int p=0;
            for(int y:ys) {
                if(!child[p].count(y)){
                    int i=g.size();
                    child[p][y]=i;
                    g[p].children.push_back(i);
                    child.emplace_back();
                    g.emplace_back(); g[i].t=g[p].t+1;
                    g[i].up=p; g[i].glyph=y;
                }
                p=child[p][y];
            }
        }
        // Remove terminal leaves: their glyph still constrains the parent.
        vector<int> moveTo(g.size(),-1);
        for(size_t p=0;p<g.size();++p) {
            Vertex& v=g[p];
            for(int u=0;u<A+int(!p);++u) {
                int a=p?(u+d.K[v.t])%A:u;
                if(!p && d.first>=0 && a!=d.first) continue;
                bool ok=true;
                for(int q:v.children) if(d.D[a][g[q].glyph]<0) ok=false;
                if(!ok) continue;
                v.base|=bit(u);
                for(int q:v.children) {
                    int x=d.D[a][g[q].glyph];
                    g[q].letter[u]=x;
                    g[q].rows[x]|=bit(u);
                    g[q].alphabet|=bit(x);
                }
            }
        }
        vector<Vertex> layers;
        for(int p=0;p<(int)g.size();++p) if(!g[p].children.empty()){
            moveTo[p]=layers.size();
            if(!p || g[p].children.size()>1) anchors.push_back(moveTo[p]);
            layers.push_back(g[p]);
        }
        for(auto &v:layers){
            if(v.up>=0) v.up=moveTo[v.up];
            vector<int> out;
            for(int q:v.children) if(moveTo[q]>=0) out.push_back(moveTo[q]);
            v.children.swap(out);
        }
        g.swap(layers);
        n=g.size(); assert(n<1500);
        stride=((n+15)/16)*16;
        chosen.assign(n,-1);
        memory.resize((A+1)*stride,3);
        filters.resize(A*A*stride,~Mask(0));
        for(int i=0;i<n;++i) dom(0)[i]=g[i].base;
        for(int i=1;i<n;++i){
            auto& v=g[i];
            for(int x=0;x<A;x++) for(int u=0;u<A;u++){
                Mask* keep=filter(A*x+u);
                if(!v.rows[x]) keep[i]&=~bit(u);
                if(!(v.base&bit(u))) keep[v.up]&=~v.rows[x];
            }
        }
    }
    void rollback(size_t cut) {
        while(trail.size()>cut) {chosen[trail.back()]=-1;trail.pop_back();}
    }
    bool fix(Work &s,int i,int u) {
        if(chosen[i]>=0) return chosen[i]==u;
        chosen[i]=u; trail.push_back(i);
        if(i && chosen[g[i].up]<0) s.edges[s.n++]=i;
        for(int q:g[i].children) if(chosen[q]<0) s.edges[s.n++]=q;
        assert(s.n<1500);
        return true;
    }
    void learn(int i,int k) {
        // Each earlier entry rules out some rows by itself. Take just
        // the entries that cover the remaining rows of this dead layer.
        Mask rest=g[i].base;
        Reason r;
        for(int j=k-1;rest && j>=0;j--){
            Mask m=rest&filter(cause[j])[i];
            if(m!=rest) r.pair[r.n++]=cause[j];
            rest=m;
        }
        assert(!rest && r.n);
        ++learned;
        for(int j=0;j<r.n;j++) memo[r.pair[j]]=r;
    }
    bool bind(Work &s,int x,int u) {
        if(s.pi[x]>=0) return s.pi[x]==u;
        if(s.inv[u]>=0) return false;
        int id=x*A+u;
        s.freeX^=bit(x);s.freeU^=bit(u);
        s.pi[x]=u;s.inv[u]=x;
        Reason &r=memo[id];
        if(r.n) {
            int z=0;
            while(z<r.n && s.pi[r.pair[z]/A]==r.pair[z]%A) ++z;
            if(z==r.n){++d.extra;return false;}
        }
        int k=s.level++;
        cause[k]=id;
        Mask *src=dom(k),*dest=dom(k+1),*keep=filter(id);
        // Vectorizable independent row intersections. Only newly fixed
        // layers and empty layers require a second look.
        for(int j=0;j<stride;j+=16){
            Mask changed=0;
            for(int l=0;l<16;l++) {
                Mask a=src[j+l],b=a&keep[j+l];
                dest[j+l]=b;
                changed |= (a!=b && single(b))?bit(l):0;
            }
            while(changed){
                int i=j+low(changed);changed&=changed-1;
                if(!dest[i]) {learn(i,s.level);return false;}
                if(!fix(s,i,low(dest[i]))) return false;
            }
        }
        return true;
    }
    // A perfect matching check. Unrestricted rows take any remaining
    // unrestricted images. Test both sides of the restricted subgraph.
    static bool aug(int x,const Mask *dx,Mask &seen,int8_t *own){
        for(Mask m=dx[x]&~seen;m;m&=m-1) {
            int u=low(m);
            if(seen&bit(u)) continue;
            seen|=bit(u);
            if(own[u]<0 || aug(own[u],dx,seen,own)){own[u]=x;return true;}
        }
        return false;
    }
    static bool match(Mask variables,const Mask *ds,Mask outside) {
        // Greedy disjoint representatives. On failure, restart with augmentation.
        Mask used=0;
        for(Mask v=variables;v;v&=v-1){
            Mask opt=ds[low(v)]&~used;
            if(!opt) {
                int8_t own[30];memset(own,-1,sizeof(own));
                for(Mask f=variables;f;f&=f-1){
                    Mask seen=0;
                    if(!aug(low(f),ds,seen,own)) return false;
                }
                return true;
            }
            if(opt&outside) opt&=outside;
            used|=opt&-opt;
        }
        return true;
    }
    bool propagate(Work& s,Pick& pick) {
        while(true){
            pick=Pick{};
            Mask fx=0,fu=0, dx[30],du[30];
            int pos[30],neg[30];
            Mask* domain=dom(s.level);
            bool changed=false;
            for(int j=0;j<s.n;){
                int q=s.edges[j],p=g[q].up;
                auto& v=g[q];
                int a=chosen[p],b=chosen[q];
                if(a>=0) {
                    int x=v.letter[a];
                    if(b>=0){
                        s.edges[j]=s.edges[--s.n];
                        if(s.pi[x]<0) {
                            if(!bind(s,x,b)) return false;
                            changed=true;break;
                        }
                        if(s.pi[x]!=b) return false;
                        continue;
                    }
                    if(s.pi[x]>=0){
                        if(!(domain[q]&bit(s.pi[x])) || !fix(s,q,s.pi[x])) return false;
                        changed=true;break;
                    }
                    Mask m=domain[q]&((fx&bit(x))?dx[x]:s.freeU);
                    if(!m) return false;
                    fx|=bit(x); dx[x]=m; pos[x]=q;
                } else {
                    assert(b>=0);
                    Mask m=domain[p];
                    if(s.inv[b]>=0) m&=v.rows[s.inv[b]];
                    else {
                        Mask opt=(fu&bit(b))?du[b]:s.freeX;
                        Mask avail=0,keep=0;
                        for(Mask f=m;f;f&=f-1) {
                            int x=v.letter[low(f)];
                            if(opt&bit(x)){avail|=bit(x);keep|=f&-f;}
                        }
                        m=keep;
                        fu|=bit(b);du[b]=avail;neg[b]=q;
                    }
                    if(!m) return false;
                    if(single(m)) {
                        if(!fix(s,p,low(m))) return false;
                        changed=true;break;
                    }
                    pick.consider(p,m);
                }
                ++j;
            }
            if(changed) continue;
            // Each active letter or image can be required by many unrelated layers.
            for(Mask f=fx;f;f&=f-1) {
                int x=low(f);
                for(Mask z=fu&dx[x];z;z&=z-1)
                    if(!(du[low(z)]&bit(x))) dx[x]&=~(z&-z);
                if(!dx[x]) return false;
                if(single(dx[x])) {
                    if(!fix(s,pos[x],low(dx[x]))) return false;
                    changed=true;break;
                }
                pick.consider(pos[x],dx[x]);
            }
            if(changed) continue;
            for(Mask f=fu;f;f&=f-1) {
                int u=low(f);
                for(Mask z=fx&du[u];z;z&=z-1)
                    if(!(dx[low(z)]&bit(u))) du[u]&=~(z&-z);
                if(!du[u]) return false;
                if(single(du[u])){
                    if(!bind(s,low(du[u]),u)) return false;
                    changed=true;break;
                }
                int q=neg[u],p=g[q].up;
                Mask m=0;
                for(Mask z=du[u];z;z&=z-1) m|=g[q].rows[low(z)];
                pick.consider(p,m&domain[p]);
            }
            if(changed) continue;
            for(int i:anchors) if(chosen[i]<0) pick.consider(i,domain[i]);
            if(!match(fx,dx,~fu) || !match(fu,du,~fx)) return false;
            return true;
        }
    }
    bool search(Work &s) {
        if((++d.nodes&127)==0) d.check();
        Pick p;
        if(!propagate(s,p)){++d.conflicts;return false;}
        d.depth=max(d.depth,s.level);
        if(p.v<0){
            assert(trail.size()==g.size());
            d.row=chosen[0];
            for(Mask f=s.freeX;f;f&=f-1){
                int u=low(s.freeU);
                s.pi[low(f)]=u;s.freeU^=bit(u);
            }
            d.result.assign(s.pi,s.pi+A);return true;
        }
        ++d.branches;
        size_t cut=trail.size();
        for(Mask z=p.dom;z;z&=z-1){
            Work child;
            child.level=s.level;
            child.freeX=s.freeX;child.freeU=s.freeU;
            memcpy(child.pi,s.pi,sizeof(s.pi)); memcpy(child.inv,s.inv,sizeof(s.inv));
            child.n=s.n;
            memcpy(child.edges,s.edges,s.n*sizeof(s.edges[0]));
            if(fix(child,p.v,low(z)) && search(child)) return true;
            rollback(cut);
        }
        return false;
    }
    bool solve(){
        build();
        Work s{};
        memset(s.pi,-1,sizeof(s.pi));memset(s.inv,-1,sizeof(s.inv));
        s.freeX=s.freeU=full;
        for(int i=0;i<n;i++) {
            if(!g[i].base) return false;
            if(single(g[i].base)) fix(s,i,low(g[i].base));
        }
        for(auto pr:d.fixed) if(!bind(s,pr.first,pr.second)) return false;
        return search(s);
    }
};
int main(){return run<Rows>();}
