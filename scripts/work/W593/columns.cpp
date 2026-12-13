// Fast necessary tests for projected records. See subsets.cpp for the full decision.
#include "subsets.cpp"
#include <cstdint>

namespace col {
constexpr int N=160;
struct Record {
    int a[N],n,sum;
};
struct Poly {
    unsigned a[N];
    int n;
    void normalize(){while(n && !a[n-1])--n;}
    void diff(const Record& r,const Record& s){
        n=r.n;
        for(int j=0;j<n;j++)a[j]=(r.a[j]+83-s.a[j])%83;
        normalize();
    }
    void minor(const Record& a0,const Record& b,const Record& c){
        // a0,b,c sorted, differences against a0. Divide out x^min and x-1.
        int d=b.n-a0.n,e=c.n-a0.n;
        n=b.n+e-1;
        int accum=0;
        for(int i=0;i<n;i++){
            int u=i<b.n?b.a[i]:0,v=i<c.n?c.a[i]:0;
            accum+=u-v;
            if(i>=e)accum-=b.a[i-e]-(i-e<a0.n?a0.a[i-e]:0);
            if(i>=d)accum+=c.a[i-d]-(i-d<a0.n?a0.a[i-d]:0);
            a[i]=(accum+83*512)%83;
        }
        normalize();
    }
};
static bool possible(Poly* a,Poly* b){
    while(b->n){
        if(a->n<b->n)swap(a,b);
        if(!b->n)break;
        int off=a->n-b->n;
        unsigned c=83-a->a[a->n-1]*inv[b->a[b->n-1]]%83;
        auto* __restrict aa=a->a+off;
        auto* __restrict bb=b->a;
        for(int j=0;j<b->n;j++)aa[j]=(aa[j]+c*bb[j])%83;
        a->normalize();
    }
    if(!a->n)return true;
    for(int j=0;j<a->n-1;j++)if(a->a[j])return true;
    return false;
}
static bool filter(Record* r,bool alt){
    // Sorted by length. First handle the exceptional root x=1, including affine charts.
    bool affine=true;
    for(int i=1;i<8;i++){
        if(((r[i].sum-r[0].sum)*(r[8].n-r[0].n)-
            (r[8].sum-r[0].sum)*(r[i].n-r[0].n))%83){affine=false;break;}
    }
    if(affine)return true;
    Poly t[2];
    int found=0;
    for(int k=1;k<9 && found<2;k++){
        int i=alt?9-k:k;
        if(r[i].n==r[i-1].n)t[found++].diff(r[i],r[i-1]);
    }
    // Complete with triples on distinct lengths.
    int first=alt?8:0,second=-1;
    for(int k=1;k<9 && found<2;k++){
        int i=alt?8-k:k;
        if(r[i].n==r[first].n)continue;
        if(second==-1){second=i;continue;}
        if(r[i].n==r[second].n)continue;
        if(alt)t[found++].minor(r[i],r[second],r[first]);
        else t[found++].minor(r[first],r[second],r[i]);
    }
    assert(found==2);
    return possible(t,t+1);
}
static int decide(Record* r,bool alt){
    vector<P> records;
    for(int i=0;i<9;i++)records.emplace_back(r[i].a,r[i].a+r[i].n);
    return solve(records,alt);
}
}
extern "C" int columns(const unsigned char* input,int tail,int alt,int begin,int end,int* hits,int cap){
    using namespace col;
    int lens[]={98,102,117,101,136,123,118,119,113};
    int ix[]={0,3,1,8,2,6,7,5,4};
    int offsets[9]={};
    for(int i=1;i<9;i++)offsets[i]=offsets[i-1]+lens[i-1];
    Record r[9];
    int count=0,passed=0;
    for(int mask=begin;mask<end;mask++){
        for(int i=0;i<9;i++){
            int j=ix[i],len=lens[j]+1;
            if(!tail)len-=len%26;
            auto& row=r[i];int n=0,s=0;
            for(int start=0;start<len;start+=26){
                unsigned bits=mask;
                if(!start)bits &= ~1u;
                if(len-start<26)bits &= (1u<<(len-start))-1;
                while(bits){
                    int pos=start+__builtin_ctz(bits)-1;
                    int c=input[offsets[j]+pos];
                    row.a[n++]=c;s+=c;bits&=bits-1;
                }
            }
            row.n=n;row.sum=s;
            if(!alt)reverse(row.a,row.a+n);
            assert(n>0 && n<N && (!i || r[i-1].n<=n));
        }
        if(!filter(r,alt))continue;
        passed++;
        int val=decide(r,alt);
        if(val){
            if(count>=cap)return -1;
            hits[++count]=4*mask+val;
        }
    }
    hits[0]=count;
    return passed;
}
// For tests, accept physical projected strings in increasing length, as in the main loop.
extern "C" int checkfilter(const unsigned char* input,const int* lengths,int alt){
    col::Record r[9];
    for(int j=0;j<9;j++){
        r[j].n=lengths[j];r[j].sum=0;
        for(int i=0;i<r[j].n;i++)r[j].sum+=(r[j].a[i]=*input++);
        if(!alt)reverse(r[j].a,r[j].a+r[j].n);
    }
    return col::filter(r,alt)?col::decide(r,alt):0;
}
