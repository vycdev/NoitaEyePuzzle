// Two fingerprints of the span of an excerpt modulo observed rows.
// Hashes only prefilter. Python checks the full spaces of every collision.
#include <cstdint>
#include <algorithm>
using namespace std;
using U=uint32_t;
using L=uint64_t;
struct Row{
    U a,b;
    U nz() const { return a|b; }
    Row neg() const { return {b,a}; }
    Row add(Row d) const{
        U xu=~nz(), xd=~d.nz();
        return {(xu&d.a)|(xd&a)|(b&d.b), (xu&d.b)|(xd&b)|(a&d.a)};
    }
};
static Row read(const uint8_t* v){
    Row r{};
    for(int j=0;j<32;j++){
        r.a|=U(v[j]==1)<<j;
        r.b|=U(v[j]==2)<<j;
    }
    return r;
}
static L push(L h,Row v){
    L x=(L(v.a)<<32)|v.b;
    x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    return (h^(x^(x>>27)))*0x94d049bb133111ebULL;
}
// Insert and then clear columns from the least to most significant bit.
struct Basis{
    Row row[32];
    U used;
    void insert(Row r){
        while(r.nz()){
            int k=__builtin_ctz(r.nz());
            U bit=U(1)<<k;
            if(!(used&bit)){
                row[k]=r.a&bit?r:r.neg();
                used|=bit;
                return;
            }
            r=r.add(r.a&bit?row[k].neg():row[k]);
        }
    }
    L fingerprint(){
        L h=7;
        for(U left=used;left;){
            int k=31-__builtin_clz(left);
            U bit=U(1)<<k;
            left^=bit;
            for(U lower=left;lower;lower&=lower-1){
                Row& r=row[__builtin_ctz(lower)];
                if(bit&r.nz()) r=r.add((bit&r.a)?row[k].neg():row[k]);
            }
            h=push(h,row[k]);
        }
        return h;
    }
};
// Project to kernel coordinates using dot products, then pivot in reverse.
static Row project(Row r,const Row* tests,int dim){
    Row d{};
    for(int k=0;k<dim;k++){
        Row s=tests[k];
        U x=(r.a&s.a)|(r.b&s.b);
        U y=(r.a&s.b)|(r.b&s.a);
        int q=(__builtin_popcount(x)+2*__builtin_popcount(y))%3;
        d.a|=U(q==1)<<k;
        d.b|=U(q==2)<<k;
    }
    return d;
}
static L reverse_reduce(Row* rows,int dim,int& rank){
    rank=0;
    for(int k=dim-1;k>=0 && rank<12;k--){
        U mask=U(1)<<k;
        int j=rank;
        while(j<12 && !(mask&rows[j].nz())) j++;
        if(j==12) continue;
        swap(rows[j],rows[rank]);
        if(mask&rows[rank].b) rows[rank]=rows[rank].neg();
        for(j=0;j<12;j++) if(j!=rank && (rows[j].nz()&mask)){
            Row& x=rows[j];
            x=x.add((x.a&mask)?rows[rank].neg():rows[rank]);
        }
        rank++;
    }
    L h=11;
    for(int j=0;j<rank;j++) h=push(h,rows[j]);
    return h;
}
extern "C" void keys(int route,const uint8_t* text,const int* offsets,int n,
                     const uint8_t* info,int count,U active,L* hashes,uint8_t* ranks){
    Row common[32];
    Basis base{};
    for(int i=0;i<count;i++){
        common[i]=read(info+32*i);
        base.insert(common[i]);
    }
    for(int i=0;i<n;i++){
        const uint8_t* p=text+3*offsets[i];
        Row r[12]={};
        for(int k=0;k<32;k++){
            for(int j=0;j<12;j++){
                r[j].a|=U(p[12*k+j]==1)<<k;
                r[j].b|=U(p[12*k+j]==2)<<k;
            }
        }
        if(!route){
            Basis b=base;
            for(Row x:r) b.insert({x.a&active,x.b&active});
            ranks[i]=__builtin_popcount(b.used);
            hashes[i]=b.fingerprint();
        } else {
            for(Row& x:r) x=project(x,common,count);
            int rank=0;
            hashes[i]=reverse_reduce(r,count,rank);
            ranks[i]=rank+__builtin_popcount(active)-count;
        }
    }
}
