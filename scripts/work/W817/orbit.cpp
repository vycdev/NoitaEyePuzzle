// Integer consequences of the supplied text and equality pattern only.
// The checker at the end uses the signed edge weights, not the elimination.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <numeric>
#include <vector>
#include <cstdlib>
using U=unsigned char;
using Z=int64_t;
using Wide=__int128_t;
constexpr int A=30,T=240,G=83,D=2*A;
using Form=std::array<int,D>;
using Weights=std::array<Z,T>;
constexpr Z lim=100000000;
constexpr Wide wlim=Wide(1)<<57;

struct Term {
    int t,u,col,sign;
    Form v,beta;
};

struct Solver {
    const U *txt,*wire;
    int a,n;
    Form P[T]; // reader and all earlier counts
    int parent[A],prev[T],reps[G],last[G];
    Term basis[D];
    int rank=0;
    bool limited=false;
    int root(int i){
        while(parent[i]!=i) i=parent[i];
        return i;
    }
    Solver(const U*x,const U*g,int a,int n,int cut):txt(x),wire(g),a(a),n(n){
        assert(n<=T && a<=A);
        std::iota(parent,parent+a,0);
        std::fill_n(last,G,-1); std::fill_n(reps,G,-1);
        Form count{};
        for(int i=0;i<n;i++){
            if(i==cut) count.fill(0);
            assert(x[i]<a && g[i]<G);
            P[i]=count;
            P[i][x[i]]=1;
            count[x[i]+a]++;
            int j=prev[i]=last[g[i]];
            if(j>=0) parent[root(x[i])]=root(x[j]);
            else reps[g[i]]=i;
            last[g[i]]=i;
        }
    }

    bool reduce(Form &v,Form *steps){
        for(int i=0;i<rank;i++){
            auto &r=basis[i];
            int b=v[r.col];
            if(steps) (*steps)[i]=b;
            if(!b) continue;
            for(int j=0;j<2*a;j++){
                Z x=Z(v[j])-Z(b)*r.v[j];
                if(x < -lim || x>lim) {limited=true;return false;}
                v[j]=int(x);
            }
        }
        return true;
    }

    bool pivot(int t,int u){
        if(rank>=2*a) return false;
        Term &r=basis[rank];
        r.t=t; r.u=u;
        r.v=P[t];
        for(int i=0;i<2*a;i++) r.v[i]-=P[u][i];
        if(!reduce(r.v,&r.beta)) return false;
        for(int i=0;i<2*a;i++) if(r.v[i]==1 || r.v[i]==-1){
            r.col=i;
            r.sign=r.v[i];
            if(r.sign<0) for(int j=0;j<2*a;j++) r.v[j]=-r.v[j];
            ++rank;
            return true;
        }
        return false;
    }

    bool back(int t,int u,bool glyph,Weights &proof){
        Form v{},steps{};
        if(glyph) for(int j=0;j<2*a;j++) v[j]=P[t][j]-P[u][j];
        else {v[t]=1;v[u]=-1;}
        if(!reduce(v,&steps)) return false;
        assert(std::all_of(v.begin(),v.end(),[](int j){return j==0;}));
        Wide mult[D],w[T]={};
        for(int k=0;k<rank;k++) mult[k]=steps[k];
        if(glyph) {w[t]=1;w[u]=-1;}
        for(int i=rank-1;i>=0;i--){
            auto &r=basis[i];
            Wide h=mult[i]*r.sign;
            if(h < -wlim || h>wlim) {limited=true;return false;}
            w[r.t]-=h; w[r.u]+=h;
            for(int j=0;j<i;j++) mult[j]-=h*r.beta[j];
        }
        for(int i=0;i<n;i++){
            if(w[i]<-wlim || w[i]>wlim) {limited=true;return false;}
            proof[i]=Z(w[i]);
        }
        return true;
    }

    int test(int component,Weights &proof){
        rank=0;
        bool used[T]={};
        for(int pass=0;pass<4;pass++){
            int old=rank;
            for(int i=0;i<n;i++) if(prev[i]!=-1 && !used[i] && root(txt[i])==component)
                used[i]=pivot(i,prev[i]);
            if(old==rank) break;
        }
        if(!rank) return 0;
        // A collision of the reduced forms supplies a target for back-substitution.
        for(int type=1;type<=2;type++){
            Form reduced[G]; int labels[G],h=0;
            for(int i=0;i<(type==1?G:a);i++){
                int t=type==1?reps[i]:i;
                if(t<0 || root(type==1?txt[t]:i)!=component) continue;
                Form v{};
                if(type==1) v=P[t]; else v[i]=1;
                if(!reduce(v,nullptr)) continue;
                for(int j=0;j<h;j++) if(v==reduced[j] && back(t,labels[j],type==1,proof)) return type;
                labels[h]=t;reduced[h++]=v;
            }
        }
        return 0;
    }
    int solve(Weights &proof){
        for(int c=0;c<a;c++) if(parent[c]==c)
            if(int r=test(c,proof)) return r;
        return limited?-1:0;
    }
};

// Separate verifier. Flood the incidence graph directly, then for every
// earlier letter count its signed multiplicity in later rows of its panel.
int verify(const U*x,const U*g,int a,int n,int cut,const Weights &w,Z &maximum){
    int start=0;
    while(start<n && !w[start]) ++start;
    assert(start<n);
    bool letters[A]={},cards[G]={};
    letters[x[start]]=true;
    bool changed=true;
    while(changed){
        changed=false;
        for(int i=0;i<n;i++) if(letters[x[i]]!=cards[g[i]]){
            letters[x[i]]=cards[g[i]]=true;
            changed=true;
        }
    }
    Wide reader[A]={},glyph[G]={},step[A]={},later=0;
    for(int i=n-1;i>=0;i--){
        if(i==cut-1) later=0;
        assert(!w[i] || (letters[x[i]] && cards[g[i]]));
        reader[x[i]]+=w[i]; glyph[g[i]]-=w[i];
        step[x[i]]+=later;
        later+=w[i];
        maximum=std::max(maximum,std::abs(w[i]));
    }
    for(int i=0;i<a;i++) assert(step[i]==0);
    int nr=0,ng=0;
    for(auto z:reader) {assert(z>=-1 && z<=1);nr+=z!=0;}
    for(auto z:glyph) {assert(z>=-1 && z<=1);ng+=z!=0;}
    assert((ng==2 && !nr)||(nr==2 && !ng));
    return ng==2?1:2;
}

extern "C" Z orbit(const U*book,const int *offsets,int stride,int a,const U*g,int n,
                   int cut,int count,int *out,Z *examples){
    Z maximum=0;
    for(int k=0;k<count;k++){
        U txt[T];
        assert(stride==1 || stride==2);
        std::copy_n(book+offsets[k*stride],cut,txt);
        if(stride==2) std::copy_n(book+offsets[k*stride+1],n-cut,txt+cut);
        else assert(cut==n);
        Solver s(txt,g,a,n,cut);
        Weights proof;
        int r=s.solve(proof);
        if(r>0){
            assert(verify(txt,g,a,n,cut,proof,maximum)==r);
            if(examples) std::copy_n(proof.data(),n,examples+k*n);
        }
        out[k]=r;
    }
    return maximum;
}
