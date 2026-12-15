#include "crt.cpp"

// Row echelon over Z/m with a terminal row identity for each printed card.
// A column pivot d divides m. When it changes, its annihilator m/d
// may add information on later columns.
using Line=std::array<int,D+T>;
struct Howell {
    Line B[D];
    int lead[D]={},mod,d,width;
    Howell(int m,int d,int n):mod(m),d(d),width(d+n){}
    int reduce(int x) const {int z=x%mod; return z<0?z+mod:z;}
    void combine(Line &v,const Line &b,int f,int j){
        if(!f) return;
        for(int k=j;k<width;k++) v[k]=reduce(v[k]+f*b[k]);
    }
    void insert(Line &v,int from=0){
        for(int j=from;j<d;j++) if(int x=v[j]){
            auto &b=B[j];int y=lead[j];
            if(y && x%y==0){
                combine(v,b,-x/y,j);
                continue;
            }
            if(!y){
                int g=std::gcd(x,mod),u=1;
                while((x*u)%mod!=g || std::gcd(u,mod)!=1) ++u;
                assert(u<mod);
                lead[j]=g;
                std::fill_n(b.begin(),j,0);
                for(int k=j;k<width;k++) b[k]=v[k]*u%mod;
                if(g==1) return;
                for(int k=j;k<width;k++) v[k]=(mod/g)*b[k]%mod;
                continue;
            }
            int g=std::gcd(x,y),c=1;
            while((g-c*x)%y) c++;
            int a=(g-c*x)/y;
            assert(a*y+c*x==g);
            for(int k=j;k<width;k++){
                int old=b[k];
                b[k]=reduce(a*old+c*v[k]);
                v[k]=reduce((y/g)*v[k]-(x/g)*old);
            }
            lead[j]=g;
            if(g>1){
                Line extra{};
                combine(extra,b,mod/g,j);
                insert(extra,j+1);
            }
        }
    }
    void normal(Line &v){
        for(int j=0;j<d;j++) if(lead[j] && v[j]>=lead[j])
            combine(v,B[j],-v[j]/lead[j],j);
    }
};

// For tiny exhaustive comparison. Test whether a particular target
// annihilates every point solving the homogeneous system.
extern "C" int span(int m,int d,int n,const U *rows,const U *target){
    Howell H(m,d,0);
    for(int i=0;i<n;i++){
        Line v{};std::copy_n(rows+d*i,d,v.begin());H.insert(v);
    }
    Line v{};std::copy_n(target,d,v.begin());H.normal(v);
    return std::all_of(v.begin(),v.begin()+d,[](int x){return x==0;});
}

struct Case {
    Solver &s;
    int h=0,comp=-1,nrows=0,at[T];
    Case(Solver &s):s(s){
        for(int i=0;i<s.a;i++) if(s.root(i)==i){
            int count=0;
            for(int j:s.reps) count+=j>=0 && s.root(s.txt[j])==i;
            if(count>h){comp=i;h=count;}
        }
        for(int t=0;t<s.n;t++) if(s.prev[t]>=0 && s.root(s.txt[t])==comp) at[nrows++]=t;
    }
    int collision(int m,int k,Z *sample){
        int d=s.a*2;
        Howell H(k,d,nrows);
        for(int i=0;i<nrows;i++){
            int t=at[i],u=s.prev[t];
            Line v{};
            for(int j=0;j<d;j++) v[j]=H.reduce(s.P[t][j]-s.P[u][j]);
            v[d+i]=1;H.insert(v);
        }
        for(int kind=1;kind<=2;kind++){
            Line forms[G];
            int labels[G],count=0;
            for(int i=0;i<(kind==1?G:s.a);i++){
                int t=kind==1?s.reps[i]:i;
                if(t<0 || s.root(kind==1?s.txt[t]:t)!=comp) continue;
                auto &v=forms[count];
                std::fill_n(v.begin(),d+nrows,0);
                if(kind==1) for(int j=0;j<d;j++) v[j]=s.P[t][j]%k;
                else v[i]=1;
                H.normal(v);
                int other[G],hits=0;
                for(int j=0;j<count;j++){
                    if(!std::equal(v.begin(),v.begin()+d,forms[j].begin())) continue;
                    other[hits++]=j;
                    if(hits==m/k) break;
                }
                if(hits==m/k){
                    bool used[G]={};used[i]=true;
                    for(int j=0;j<hits;j++){
                        int u=labels[other[j]];
                        int label=kind==1?s.wire[u]:u;
                        assert(!used[label]);used[label]=true;
                        Weights w{};
                        if(kind==1){w[t]=1;w[u]=-1;}
                        for(int r=0;r<nrows;r++){
                            int a=at[r],b=s.prev[a],x=v[d+r]-forms[other[j]][d+r];
                            w[a]+=x;w[b]-=x;
                        }
                        verify_crt(s.txt,s.wire,s.n,s.n,kind,i,label,w,k);
                        if(sample) std::copy_n(w.data(),s.n,sample+j*s.n);
                    }
                    return kind;
                }
                labels[count++]=t;
            }
        }
        return 0;
    }
};

extern "C" void close_panel(const U *book,int a,const U*g,int n,int *result,int *divisor,Z *sample){
    Solver s(book,g,a,n,n);
    Case trial(s);
    int h=trial.h;result[0]=h;
    // Independent size check by graph flood, separate from union-find.
    bool letters[A]={},cards[G]={};
    letters[trial.comp]=true;
    for(int z=0;z<a;z++){
        for(int i=0;i<n;i++) if(letters[book[i]]) cards[g[i]]=true;
        for(int i=0;i<n;i++) if(cards[g[i]]) letters[book[i]]=true;
    }
    assert(std::count(cards,cards+G,true)==h);
    if(h<2) return;
    for(int m=h;m<=83;m++){
        for(int k=m;k>1;k--) if(!(m%k)){
            int r=trial.collision(m,k,sample?sample+m*G*n:nullptr);
            if(r){result[m]=r;divisor[m]=k;break;}
        }
        if(!result[m]) break;
    }
}
