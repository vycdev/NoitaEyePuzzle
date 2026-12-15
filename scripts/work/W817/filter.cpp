// Two local screens. Return 0 for consistent, -1 for a cycle conflict and
// a positive prime power for a modular contradiction. No text is selected.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <numeric>
#include <vector>

using U=unsigned char;
constexpr int MAXA=31, MAXL=128;
struct At {int cycle,t,m;};
struct Factor {int p,q,inv[84];};
struct Frame {
    int a, n;
    At pt[83];
    std::vector<Factor> fs;
    Frame(int a,int n,const U *B,const U *S,int route):a(a),n(n) {
        int step[83],seen[83]={},maxq[84]={};
        if(route) for(int j=0;j<n;j++) step[S[j]]=j;
        else for(int j=0;j<n;j++) step[j]=S[j];
        for(int j=0;j<n;j++){
            int i=route?n-1-j:j;
            if(seen[i]) continue;
            int k=i,l=0;
            do {seen[k]=1;l++;k=step[k];} while(k!=i);
            for(int t=0;t<l;t++,k=step[k]) pt[B[k]]={i,t,l};
            for(int p=2;l>1;++p){
                int q=1;while(l%p==0){q*=p;l/=p;}
                if(q>1) maxq[p]=std::max(maxq[p],q);
            }
        }
        for(int p=2;p<=n;p++) if(maxq[p]){
            Factor f{p,maxq[p],{}};
            for(int i=1;i<f.q;i++)
                for(int j=1;j<f.q;j++) if(i*j%f.q==1) f.inv[i]=j;
            fs.push_back(f);
        }
        if(route) std::reverse(fs.begin(),fs.end());
    }
};
int mod(int v,int q){int x=v%q;return x<0?x+q:x;}

// A: consecutive visits. For local windows, reuse the previous-visit index.
// Multiply rows by q/gcd(q,m) so each system is over one prime power.
// Eliminate a unit at a time. When none remains, divide all rows AND modulus by p.
using Row=std::array<int,MAXA+1>;
bool batch(Row *rows,int h,int a,const Factor &f){
    int q=f.q;
    while(h && q>1){
        int k=-1,j=-1;
        for(int i=h-1;i>=0 && k<0;--i)
            for(int c=0;c<a;c++) if(rows[i][c]%f.p) {k=i;j=c;break;}
        if(k<0){
            for(int i=0;i<h;i++){
                if(rows[i][a]%f.p) return false;
                for(int c=0;c<=a;c++) rows[i][c]/=f.p;
            }
            q/=f.p;
            continue;
        }
        --h;
        if(k!=h) std::swap(rows[k],rows[h]);
        auto &v=rows[h];
        const int inv=f.inv[v[j]];
        for(int c=0;c<=a;c++) v[c]=(v[c]*inv)%q;
        for(int i=0;i<h;i++) if(int z=rows[i][j]){
            auto &r=rows[i];
            for(int c=0;c<=a;c++) r[c]=mod(r[c]-z*v[c],q);
        }
    }
    return true;
}
int run_a(const Frame &f,const U *x,const At *u,int len,const U *gap){
    int L[MAXL],R[MAXL],cnt=0;
    for(int i=0;i<len;i++) if(gap[i]){
        int j=i-gap[i];
        if(u[j].cycle!=u[i].cycle) return -1;
        L[cnt]=j;R[cnt++]=i;
    }
    Row rows[MAXL];
    for(auto &z:f.fs){
        int h=0;
        for(int k=0;k<cnt;k++){
            int i=R[k],j=L[k],q=z.q,m=std::gcd(q,u[i].m);
            if(m==1) continue;
            auto &r=rows[h++]; r.fill(0);
            for(int t=j;t<i;t++) r[x[t]]++;
            r[f.a]=u[i].t-u[j].t;
            for(int c=0;c<=f.a;c++) r[c]=mod(r[c],m)*(q/m);
        }
        if(!batch(rows,h,f.a,z)) return z.q;
    }
    return 0;
}

// B: first occurrences, inverse cycles, incremental leading-column basis.
// Retain a combination of original rows. A nonunit pivot also implies its
// annihilator multiple, which can constrain a later column. Reinsert that
// multiple whenever a nonunit pivot is installed.
struct Proof {
    int a,q,h=0;
    Row original[MAXL];
    struct Record { Row r; int w[MAXL]; };
    Record basis[MAXA];
    int lead[MAXA]={};
    Proof(int a,int q):a(a),q(q){}
    bool insert(Record &v){
        for(int j=0;j<a;j++) if(int x=v.r[j]){
            int d=std::gcd(x,q);
            if(lead[j] && d>=lead[j]){
                auto &b=basis[j]; int k=x/lead[j];
                for(int t=j;t<=a;t++) v.r[t]=mod(v.r[t]-k*b.r[t],q);
                for(int t=0;t<h;t++) v.w[t]=mod(v.w[t]-k*b.w[t],q);
                continue;
            }
            int u=1;
            while((u*x)%q!=d) ++u;
            assert(u<q && std::gcd(u,q)==1);
            for(int t=j;t<=a;t++) v.r[t]=(v.r[t]*u)%q;
            for(int t=0;t<h;t++) v.w[t]=(v.w[t]*u)%q;
            bool old=lead[j];
            if(old) std::swap(v,basis[j]);
            else basis[j]=v;
            lead[j]=d;
            if(d>1){
                Record b=basis[j];
                for(int t=j;t<=a;t++) b.r[t]=(b.r[t]*(q/d))%q;
                for(int t=0;t<h;t++) b.w[t]=(b.w[t]*(q/d))%q;
                if(!insert(b)) return false;
            }
            if(!old) return true;
            --j; // reduce the displaced pivot
        }
        if(v.r[a]==0) return true;
        // Re-evaluate the certificate against the untouched rows. Every column
        // must vanish, and the proposed right side must be nonzero.
        for(int t=0;t<=a;t++){
            int sum=0;
            for(int i=0;i<h;i++) sum+=v.w[i]*original[i][t];
            assert(sum%q==v.r[t] && ((t==a)==(sum%q!=0)));
        }
        return false;
    }
    bool add(const Row &r){
        Record v{};
        original[h]=v.r=r; v.w[h++]=1;
        return insert(v);
    }
};
int run_b(const Frame &f,const U *x,const At *u,int len){
    int first[MAXA],ix[MAXL],h=0;
    std::fill_n(first,f.a,-1);
    for(int i=0;i<len;i++){
        int &j=first[x[i]];
        if(j==-1) j=i;
        else {
            if(u[i].cycle!=u[j].cycle) return -1;
            ix[h++]=i;
        }
    }
    Row prefix[MAXL]; prefix[0].fill(0);
    for(int i=1;i<len;++i){
        prefix[i]=prefix[i-1];
        prefix[i][x[i-1]]++;
    }
    for(auto &z:f.fs){
        Proof pf(f.a,z.q);
        for(int k=0;k<h;k++){
            int i=ix[k],j=first[x[i]];
            int g=std::gcd(u[i].m,z.q);
            if(g==1) continue;
            Row r{};
            for(int l=0;l<f.a;l++)
                r[l]=(prefix[i][l]-prefix[j][l])%g*(z.q/g);
            r[f.a]=mod(u[i].t-u[j].t,g)*(z.q/g);
            if(!pf.add(r)) return z.q;
        }
    }
    return 0;
}

// Precompute previous-use distances once per book, truncating at the left edge.
extern "C" void gaps(const U *book,int n,U *result){
    int last[MAXA]; std::fill_n(last,MAXA,-MAXL);
    for(int i=0;i<n;i++){
        result[i]=std::min(i-last[book[i]],MAXL);
        last[book[i]]=i;
    }
}
extern "C" void local(int route,int a,int n,const U *B,const U *S,const U *wire,
                      const U *book,const U *gaps,const int *starts,int count,int len,int *out,int target){
    assert(a<=MAXA && len<=MAXL && n<=83);
    Frame f(a,n,B,S,route);
    At u[MAXL];
    for(int i=0;i<len;i++) {
        u[i]=f.pt[wire[i]];
        if(target>=0 && u[i].cycle!=f.pt[B[target]].cycle) u[i].m=1;
    }
    for(int k=0;k<count;k++){
        int off=starts[k];
        if(route) out[k]=run_b(f,book+off,u,len);
        else {
            U gap[MAXL];
            for(int i=0;i<len;i++) gap[i]=gaps[off+i]<=i?gaps[off+i]:0;
            out[k]=run_a(f,book+off,u,len,gap);
        }
    }
}

// Both resets share first-occurrence anchors. Use original signed prefix counts,
// without any concatenation across the boundary.
extern "C" int joint(int a,int n,const U *B,const U *S,const U *wire,
                     const U *text,int len,int reset,int target){
    Frame f(a,n,B,S,1);
    assert(len<=MAXL);
    int seen[MAXA]={};
    At anchor[MAXA]; Row before[MAXA],rows[MAXL];
    int mods[MAXL],h=0;
    Row p{};
    for(int t=0;t<len;t++){
        if(t==reset) p.fill(0);
        int x=text[t];
        At u=f.pt[wire[t]];
        if(seen[x]){
            if(anchor[x].cycle!=u.cycle) return -1;
            for(int j=0;j<a;j++) rows[h][j]=p[j]-before[x][j];
            rows[h][a]=u.t-anchor[x].t;
            mods[h++]=(target<0 || u.cycle==f.pt[B[target]].cycle)?u.m:1;
        }else{
            seen[x]=1; anchor[x]=u; before[x]=p;
        }
        p[x]++;
    }
    for(auto &z:f.fs){
        Proof pf(a,z.q);
        for(int i=0;i<h;i++){
            int g=std::gcd(mods[i],z.q);
            if(g==1) continue;
            Row r{};
            for(int j=0;j<=a;j++) r[j]=mod(rows[i][j],g)*(z.q/g);
            if(!pf.add(r)) return z.q;
        }
    }
    return 0;
}
