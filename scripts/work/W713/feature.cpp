// Rank of each projective combination of L history blocks. The two
// bases use different free variables. Tests are compared pointwise.
#include <cstdint>
#include <algorithm>
#include <cassert>
#include <vector>
#include <array>
using namespace std;
using u8=uint8_t;
using Bits=unsigned __int128;
struct Planes{
    Bits one=0,two=0;
    void add(Planes b,int q){
        if(q==2){one^=b.one;return;}
        Bits free=~(one|two),empty=~(b.one|b.two);
        Bits pos=(one&empty)|(b.one&free)|(two&b.two);
        two=(two&empty)|(b.two&free)|(one&b.one);
        one=pos;
    }
    void flip(int q){if(q==3)swap(one,two);}
    int col()const{
        Bits z=one|two;
        return uint64_t(z)? __builtin_ctzll(z):64+__builtin_ctzll(z>>64);
    }
};
static int rank_bits(vector<Planes> &rows,int q,int d){
    Planes basis[128]{};
    int rank=0;
    for(Planes r:rows){
        while(r.one|r.two){
            int i=r.col();
            Planes v=basis[i];
            if(!(v.one|v.two)){
                if((r.two>>i)&1)r.flip(q);
                basis[i]=r;
                if(++rank==d)return rank;
                break;
            }
            if((r.one>>i)&1)v.flip(q);
            r.add(v,q);
        }
    }
    return rank;
}
// Standard affine chart: last nonzero coefficient is 1.
extern "C" int combinations(int q,int L,int m,int d,const u8 *data,u8 *answer){
    assert(d<=128);
    vector<Planes> forms(L*m);
    for(int i=0;i<L*m;i++)for(int j=0;j<d;j++){
        u8 v=data[i*d+j];
        if(v==1)forms[i].one|=Bits(1)<<j;
        if(v==2)forms[i].two|=Bits(1)<<j;
    }
    vector<Planes> rows(m);
    int index=0,steps=1;
    for(int k=0;k<L;k++,steps*=q){
        for(int word=0;word<steps;word++){
            copy_n(forms.begin()+k*m,m,rows.begin());
            int a=word;
            for(int j=0;j<k;j++,a/=q)if(a%q){
                for(int r=0;r<m;r++){
                    auto x=forms[j*m+r];
                    if(a%q==2)x.flip(q);
                    rows[r].add(x,q);
                }
            }
            answer[index++]=rank_bits(rows,q,d);
        }
    }
    return index;
}

template<int q> static int transpose_ranks(int L,int m,int d,const u8 *data,u8 *answer){
    // Ordinary byte arithmetic on d vectors each with m coordinates.
    vector<u8> mat(d*m);
    int index=0,limit=1;
    for(int i=0;i<L;i++)limit*=q;
    for(int word=1;word<limit;word++){
        int n=word;
        while(n>=q)n/=q;
        if(n!=1)continue;
        fill(mat.begin(),mat.end(),0);
        n=word;
        for(int j=0;n;j++,n/=q){
            int v=n%q;
            if(v)for(int c=0;c<m*d;c++)mat[c]+=v*data[j*m*d+c];
        }
        for(auto &c:mat)c%=q;
        int rank=0;
        for(int j=m-1;j>=0 && rank<d;j--){
            int z=rank;
            while(z<d && mat[z*m+j]==0)++z;
            if(z==d)continue;
            u8 *p=&mat[rank*m];
            if(z!=rank)swap_ranges(p,p+j+1,&mat[z*m]);
            for(int i=rank+1;i<d;i++){
                u8* r=&mat[i*m];
                int scale=(q-r[j])*p[j]%q;
                if(scale)for(int k=0;k<j;k++)r[k]=(r[k]+scale*p[k])%q;
            }
            rank++;
        }
        answer[index++]=rank;
    }
    return index;
}
extern "C" int transposed(int q,int L,int m,int d,const u8 *data,u8 *answer){
    assert(L<=10);
    if(q==2)return transpose_ranks<2>(L,m,d,data,answer);
    return transpose_ranks<3>(L,m,d,data,answer);
}
