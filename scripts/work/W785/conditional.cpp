// Conditional NC control. The first two letter moves are conditioned on
// coincident exits + disjoint swaps. All later letter moves are ordinary.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>

using Deck=std::array<int,83>;
using Pattern=std::array<int,5>;
struct Key {
    Deck S,U[7];
    int h[7],linked,common,w,z;
};
static std::mt19937_64 rng;
static int pick(int n) {return std::uniform_int_distribution<int>(0,n-1)(rng);}

static Key sample(int A,int activity){
    // W767 samples S on the readers first. Its distribution is uniform on
    // permutations with S(R) disjoint from R. Sample the inverse instead.
    Key k;
    Deck slots;
    std::iota(slots.begin(),slots.end(),0);
    for(int i=0;i<A;i++){
        int j=A+i+pick(83-A-i);
        std::swap(slots[A+i],slots[j]);
        k.S[slots[A+i]]=i;
        if(i<7) k.h[i]=slots[A+i];
    }
    for(int i=A;i<2*A;i++) slots[i]=i-A;
    // The complement of h is slots A..82 (R plus unused non-readers).
    for(int i=A;i<83;i++){
        std::swap(slots[i],slots[i+pick(83-i)]);
        k.S[slots[i]]=i;
    }
    k.linked=pick(2);
    k.common=k.h[1-k.linked];
    do {
        k.w=pick(83); k.z=pick(83);
    } while(k.w==k.z || k.w==k.h[0] || k.w==k.h[1] || k.z==k.h[0] || k.z==k.h[1]);
    k.U[0]=k.U[1]=k.S;
    std::swap(k.U[k.linked][k.h[0]],k.U[k.linked][k.h[1]]);
    std::swap(k.U[1-k.linked][k.w],k.U[1-k.linked][k.z]);
    for(int x=2;x<7;x++){
        k.U[x]=k.S;
        if(activity==50 && !pick(2)) continue;
        int a,b;
        do {
            a=pick(83);b=pick(83);
        } while(a==b || (a==k.h[x] && b<A) || (b==k.h[x] && a<A));
        std::swap(k.U[x][a],k.U[x][b]);
    }
    return k;
}

static void grow(std::vector<Pattern>& pats,Pattern &p,int t,int firstUnused) {
    if(t==5){
        pats.push_back(p);
        return;
    }
    for(int i=0;i<=firstUnused;i++){
        p[t]=i;
        grow(pats,p,t+1,firstUnused+(i==firstUnused));
    }
}

// Compare with two physical decks. Start with different card names in
// the two panels. Undo the old chart using the known initial mapping.
static void physical(const Key& k,int A,const Pattern &p,const int *pos){
    Deck x,y;
    std::iota(x.begin(),x.end(),0);
    for(int i=0;i<83;i++) y[i]=(17*i+5)%83;
    const auto chart=y;
    for(int i=0;i<7;i++){
        Deck d=k.U[i];
        std::sort(d.begin(),d.end());
        assert(d==x);
        for(int r=0;r<A;r++) assert(k.U[i][r]!=i);
        if(i<2) assert(k.U[i][k.common]==i);
    }
    auto gather=[](Deck& d,const Deck& move){
        Deck old=d;
        for(int j=0;j<83;j++) d[j]=old[move[j]];
    };
    int left=x[0],right=y[1];
    gather(x,k.U[0]);gather(y,k.U[1]);
    for(int i=0;i<5;i++){
        int g=x[p[i]],h=y[p[i]];
        bool returns=g==left && h==right;
        bool second=chart[g]!=h && g!=0 && g!=1;
        assert(returns==(pos[i]==k.common));
        assert(second==(pos[i]==k.w || pos[i]==k.z));
        assert((chart[g]!=h)==(second || pos[i]==k.h[0] || pos[i]==k.h[1]));
        gather(x,k.U[p[i]]);gather(y,k.U[p[i]]);
    }
}

int main(int argc,char** argv){
    assert(argc==5);
    int A=std::stoi(argv[1]),activity=std::stoi(argv[2]),n=std::stoi(argv[3]);
    rng.seed(std::stoull(argv[4]));
    std::vector<Pattern> patterns;
    Pattern temp;
    grow(patterns,temp,0,2);
    assert(patterns.size()==674);
    std::vector<int> any(patterns.size()),ordered(patterns.size());
    for(int j=0;j<n;j++){
        Key k=sample(A,activity);
        for(size_t i=0;i<patterns.size();i++){
            const auto &p=patterns[i];
            const Deck &a=k.U[p[0]], &b=k.U[p[1]], &c=k.U[p[2]], &d=k.U[p[3]];
            // Absolute slot in the common coordinate immediately after the gap.
            int pos[]={p[0],a[p[1]],a[b[p[2]]],a[b[c[p[3]]]],a[b[c[d[p[4]]]]]};
            bool returns=false,second=false;
            for(int s:pos){
                returns|=s==k.common;
                second|=(s==k.w || s==k.z);
            }
            any[i]+=returns && second;
            ordered[i]+=(pos[2]==k.w || pos[2]==k.z) && pos[3]==k.common;
            if(j<10) physical(k,A,p,pos);
        }
    }
    for(size_t i=0;i<patterns.size();i++){
        for(int c:patterns[i]) std::cout<<c;
        std::cout<<" "<<any[i]<<" "<<ordered[i]<<"\n";
    }
}
