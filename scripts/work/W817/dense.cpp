#include "orbit.cpp"

// A new row basis for each component. Keep the integer transformation
// explicitly. Never divide a constraint by a nonunit.
constexpr int L=D+T;
using Vec=std::array<int,L>;
struct Dense {
    Solver &s;
    Vec rows[T];
    int source[T],col[D],rank=0,h=0,dim,width,component;
    bool limited=false;
    int mod;
    Dense(Solver &solver,int c,int m):s(solver),component(c),mod(m){
        dim=2*s.a;
        for(int i=0;i<s.n;i++) if(s.prev[i]>=0 && s.root(s.txt[i])==c) source[h++]=i;
        width=dim+h;
        for(int i=0;i<h;i++){
            int t=source[i],u=s.prev[t];
            for(int j=0;j<dim;j++) rows[i][j]=norm(s.P[t][j]-s.P[u][j]);
            std::fill(rows[i].begin()+dim,rows[i].begin()+width,0);
            rows[i][dim+i]=1;
        }
    }
    int norm(Z x){
        if(!mod){
            if(x>lim || x< -lim){limited=true;return 0;}
            return int(x);
        }
        int z=x%mod;
        if(z>mod/2) z-=mod;
        if(z< -mod/2) z+=mod;
        return z;
    }
    void sub(Vec &x,const Vec &y,int k){
        if(!k) return;
        for(int j=0;j<width;j++) x[j]=norm(x[j]-Z(k)*y[j]);
    }
    bool build(){
        int extra=0;
        while(rank<h && rank<dim){
            Z best=INT64_MAX;
            int k=-1,j=-1;
            for(int i=rank;i<h;i++){
                auto &r=rows[i];
                Z size=0;
                int unit=-1;
                for(int c=dim-1;c>=0;c--){
                    size+=std::abs(r[c]);
                    if(std::abs(r[c])==1) unit=c;
                }
                if(unit>=0 && size<best){best=size;k=i;j=unit;}
            }
            if(k<0){
                if(mod){
                    for(int i=rank;i<h && k<0;i++)
                        for(int c=0;c<dim;c++) if(std::gcd(rows[i][c],mod)==1){
                            k=i;j=c;break;
                        }
                }
                if(k<0){
                    if(extra++>=256) break;
                    // Euclidean step using the smallest coefficient in a column.
                    // A nonzero remainder strictly decreases that magnitude.
                    bool progress=false;
                    for(int c=0;c<dim && !progress;c++){
                        int g=0,small=-1;
                        for(int i=rank;i<h;i++) if(int z=rows[i][c]){
                            if(!g || std::abs(z)<std::abs(g)){g=z;small=i;}
                        }
                        if(!g) continue;
                        for(int i=rank;i<h;i++) if(rows[i][c]%g){
                            sub(rows[i],rows[small],rows[i][c]/g);progress=true;
                            if(limited) return false;
                            break;
                        }
                    }
                    if(!progress) break;
                    continue;
                }
            }
            if(k!=rank) std::swap(rows[k],rows[rank]);
            Vec &r=rows[rank];
            if(mod){
                int inv=1;
                while((Z(inv)*r[j]-1)%mod) inv++;
                assert(inv<mod);
                for(int c=0;c<width;c++) r[c]=norm(Z(inv)*r[c]);
            } else if(r[j]<0){
                for(int c=0;c<width;c++) r[c]=-r[c];
            }
            assert(r[j]==1);
            for(int i=rank+1;i<h;i++) sub(rows[i],r,rows[i][j]);
            if(limited) return false;
            col[rank++]=j;
        }
        return true;
    }

    int test(Weights &w){
        if(!h || !build()) return 0;
        for(int kind=1;kind<=2;kind++){
            Vec forms[G]; int id[G],count=0;
            for(int i=0;i<(kind==1?G:s.a);i++){
                int t=kind==1?s.reps[i]:i;
                if(t<0 || s.root(kind==1?s.txt[t]:t)!=component) continue;
                Vec &v=forms[count];
                std::fill_n(v.begin(),width,0);
                if(kind==1) std::copy_n(s.P[t].begin(),dim,v.begin());
                else v[i]=1;
                for(int r=0;r<rank;r++) sub(v,rows[r],v[col[r]]);
                if(limited) return 0;
                if(mod) for(int j=0;j<dim;j++) v[j]=norm(v[j]);
                for(int j=0;j<count;j++){
                    auto &u=forms[j];
                    if(!std::equal(v.begin(),v.begin()+dim,u.begin())) continue;
                    w.fill(0);
                    if(kind==1){w[t]=1;w[id[j]]=-1;}
                    for(int r=0;r<h;r++){
                        int a=source[r],b=s.prev[a];
                        int k=v[dim+r]-u[dim+r];
                        w[a]+=k; w[b]-=k;
                    }
                    return kind;
                }
                id[count++]=t;
            }
        }
        return 0;
    }
};

int checkmod(Solver &s,const Weights &w,int m,int h,int kind){
    // Reconstruct from incidence only. Verify the size of the connected
    // component for the lower bound on possible cycle length.
    bool letters[A]={},cards[G]={};
    int j=0;
    while(j<s.n && !w[j]) j++;
    assert(j<s.n);
    letters[s.txt[j]]=true;
    bool changed=true;
    while(changed){
        changed=false;
        for(int i=0;i<s.n;i++) if(letters[s.txt[i]]!=cards[s.wire[i]]){
            letters[s.txt[i]]=cards[s.wire[i]]=true;changed=true;
        }
    }
    assert(std::count(cards,cards+G,true)==h);
    Z readers[A]={},steps[A]={},glyphs[G]={},later=0;
    for(int i=s.n-1;i>=0;i--){
        assert(!w[i] || letters[s.txt[i]]);
        readers[s.txt[i]]+=w[i];glyphs[s.wire[i]]-=w[i];
        steps[s.txt[i]]+=later; later+=w[i];
    }
    int nr=0,ng=0;
    for(auto x:steps) assert(x%m==0);
    for(auto x:readers) {int y=x%m;assert(!y || std::abs(y)==1 || std::abs(y)==m-1);nr+=y!=0;}
    for(auto x:glyphs) {int y=x%m;assert(!y || std::abs(y)==1 || std::abs(y)==m-1);ng+=y!=0;}
    assert(kind==1?(ng==2 && !nr):(nr==2 && !ng));
    return kind;
}

extern "C" int dense(const U*book,const int *offsets,int stride,int a,const U*g,int n,
                    int cut,int count,int *out,Z *examples){
    int limited=0;
    for(int k=0;k<count;k++){
        U txt[T];
        std::copy_n(book+offsets[k*stride],cut,txt);
        if(stride==2) std::copy_n(book+offsets[k*stride+1],n-cut,txt+cut);
        else assert(cut==n);
        Solver s(txt,g,a,n,cut);
        Weights proof;
        int r=0;
        bool overflow=false;
        for(int c=0;c<a && !r;c++) if(s.root(c)==c){
            Dense solver(s,c,0);
            r=solver.test(proof);
            overflow|=solver.limited;
        }
        if(r){
            Z peak=0;
            assert(verify(txt,g,a,n,cut,proof,peak)==r);
            if(examples) std::copy_n(proof.data(),n,examples+k*n);
        }
        limited+=overflow && !r;
        out[k]=r;
    }
    return limited;
}

// Single-panel modular certificates. Check every possible length on the
// largest component, returning the first length lacking a proof (if any).
extern "C" void modular(const U*text,int a,const U*g,int n,int *result,Z *examples){
    Solver s(text,g,a,n,n);
    int h=0,c=-1;
    for(int i=0;i<a;i++) if(s.root(i)==i){
        int size=0;
        for(int j:s.reps) size+=j>=0 && s.root(text[j])==i;
        if(size>h){h=size;c=i;}
    }
    result[0]=h;
    if(h<2) return;
    for(int m=h;m<=83;m++){
        Weights proof;
        Dense solver(s,c,m);
        int r=solver.test(proof);
        if(!r) return;
        result[m]=checkmod(s,proof,m,h,r);
        if(examples) std::copy_n(proof.data(),n,examples+m*n);
    }
}
