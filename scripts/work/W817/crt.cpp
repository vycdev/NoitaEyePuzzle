#include "orbit.cpp"

// Five small rings jointly cover every cycle length up to 83.
// Drop equations without a unit pivot. This only weakens the screen.
constexpr int Q[5]={64449749,5682231,5527393,70925632,56251525};

struct Modular {
    Term basis[D];
    int rank,q;
    int residue(Z b) const {int z=b%q;return z<0?z+q:z;}
    int inverse(int b) const {
        Z x=1,y=0;
        int n=q;
        while(n){
            int k=b/n;
            b-=k*n;std::swap(b,n);
            x-=k*y;std::swap(x,y);
        }
        return b==1?residue(x):0;
    }
    void reduce(Form &v,Form *steps) const {
        for(int i=0;i<rank;i++){
            const Term &r=basis[i];
            int b=v[r.col];
            if(steps) (*steps)[i]=b;
            if(!b) continue;
            // Pivots are normalized. Accumulate in 64 bits before reducing.
            for(int j=0;j<D;j++) if(r.v[j]) v[j]=residue(v[j]-Z(b)*r.v[j]);
        }
    }
    void build(Solver &s,int component,int mod){
        q=mod;rank=0;
        bool done[T]={};
        for(int pass=0;pass<2;pass++){
            int old=rank;
            for(int i=0;i<s.n;i++){
                int u=s.prev[i];
                if(done[i] || u<0 || s.root(s.txt[i])!=component) continue;
                assert(rank<D);
                Term &r=basis[rank];
                r.t=i;r.u=u;
                for(int j=0;j<D;j++) r.v[j]=residue(s.P[i][j]-s.P[u][j]);
                reduce(r.v,&r.beta);
                for(int j=0;j<2*s.a;j++) if(r.v[j]){
                    int inv=inverse(r.v[j]);
                    if(!inv) continue;
                    r.sign=inv;r.col=j;
                    for(int t=0;t<D;t++) if(r.v[t]) r.v[t]=residue(Z(r.v[t])*inv);
                    ++rank;
                    done[i]=true;
                    break;
                }
            }
            if(rank==old) break;
        }
    }
    void derive(const Form &v,const Form &u,Weights &proof) const {
        Form x,steps;
        for(int i=0;i<D;i++) x[i]=residue(v[i]-u[i]);
        reduce(x,&steps);
        for(int j:x) assert(!j);
        for(int i=rank-1;i>=0;i--){
            const Term &r=basis[i];
            int t=residue(Z(steps[i])*r.sign);
            proof[r.t]-=t;proof[r.u]+=t;
            for(int j=0;j<i;j++) if(r.beta[j]) steps[j]=residue(steps[j]-Z(t)*r.beta[j]);
        }
    }
};

struct Partition {
    int ids[G],classes[G],count=0;
    Form x[G];
    void add(int i,const Form &v){
        ids[count]=i; classes[count]=0;x[count++]=v;
    }
    bool refine(const Modular &m){
        Form compact[G];
        int labels[G];
        bool collision=false;
        for(int i=0;i<count;i++){
            auto &v=compact[i];
            v=x[i];
            for(int &k:v) if(k>=m.q) k%=m.q;
            m.reduce(v,nullptr);
            labels[i]=i;
            for(int j=0;j<i;j++) if(classes[i]==classes[j] && v==compact[j]){
                labels[i]=labels[j];collision=true;break;
            }
        }
        std::copy_n(labels,count,classes);
        return collision;
    }
    int pair() const{
        for(int i=1;i<count;i++) if(classes[i]!=i) return i;
        return -1;
    }
};

// Check the complete signed identity from the literal two strings. The
// nonzero positions for every modulus must share the same incidence component.
void verify_crt(const U *x,const U *g,int n,int cut,int kind,int first,int second,
                const Weights &w,Z q){
    bool letters[A]={},cards[G]={};
    if(kind==1) cards[first]=true; else letters[first]=true;
    bool more=true;
    while(more){
        more=false;
        for(int i=0;i<n;i++) if(letters[x[i]]!=cards[g[i]]){
            letters[x[i]]=cards[g[i]]=true;more=true;
        }
    }
    Z steps[A]={},reader[A]={},card[G]={},later=0;
    for(int i=n-1;i>=0;i--){
        assert(!w[i] || letters[x[i]]);
        if(i==cut-1) later=0;
        steps[x[i]]+=later;
        later+=w[i];reader[x[i]]+=w[i];card[g[i]]-=w[i];
    }
    auto target=kind==1?card:reader;
    target[first]++;target[second]--;
    for(Z v:steps) assert(!(v%q));
    for(Z v:reader) assert(!(v%q));
    for(Z v:card) assert(!(v%q));
}

int solve_crt(Solver &s,int cut,Z *examples){
    int largest=-1,h=0;
    for(int i=0;i<s.a;i++) if(s.root(i)==i){
        int size=0;
        for(int j:s.reps) size+=j>=0 && s.root(s.txt[j])==i;
        if(size>h){h=size;largest=i;}
    }
    Partition glyph,reader;
    for(int j:s.reps) if(j>=0 && s.root(s.txt[j])==largest) glyph.add(j,s.P[j]);
    for(int j=0;j<s.a;j++) if(s.root(j)==largest){
        Form v{};v[j]=1;reader.add(j,v);
    }
    Modular mods[5];
    for(int k=0;k<5;k++){
        mods[k].build(s,largest,Q[k]);
        bool g=glyph.refine(mods[k]),r=reader.refine(mods[k]);
        if(!g && !r) return 0;
    }
    int kind=glyph.pair()>=0?1:2;
    auto &list=kind==1?glyph:reader;
    int i=list.pair(),j=list.classes[i],t=list.ids[i],u=list.ids[j];
    for(int k=0;k<5;k++){
        Weights proof{};
        if(kind==1){proof[t]=1;proof[u]=-1;}
        mods[k].derive(list.x[i],list.x[j],proof);
        verify_crt(s.txt,s.wire,s.n,cut,kind,kind==1?s.wire[t]:t,kind==1?s.wire[u]:u,proof,Q[k]);
        if(examples) std::copy_n(proof.data(),s.n,examples+k*s.n);
    }
    return kind;
}

extern "C" void certificates(const U*book,const int *offsets,int stride,int a,const U*g,int n,
                             int cut,int count,int *out,Z *examples){
    for(int k=0;k<count;k++){
        U txt[T];
        std::copy_n(book+offsets[k*stride],cut,txt);
        if(stride==2) std::copy_n(book+offsets[k*stride+1],n-cut,txt+cut);
        else assert(cut==n);
        Solver s(txt,g,a,n,cut);
        out[k]=solve_crt(s,cut,examples?examples+5*n*k:nullptr);
    }
}

extern "C" void factors(int *out){
    std::copy_n(Q,5,out);
}
