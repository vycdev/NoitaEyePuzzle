// Reverse rank order. Forward half-output buckets generate incompatible
// supports. Maintain pair compatibility conditioned on the current prefix.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
#include <cstdint>
using namespace std;
constexpr int N=83;
using Bits=unsigned __int128;
using Pair=pair<int,int>;
Bits bit(int i){return Bits(1)<<i;}
Bits ban1,ban2[N],ban3[N][N],ban4[N][N][N];
Bits allow[N+1][N];
int prefix[N];
long long histogram[N+1];
int id(Bits b){
    return uint64_t(b)?__builtin_ctzll(uint64_t(b)):64+__builtin_ctzll(uint64_t(b>>64));
}
void bad(int a,int b,int c,int d){
    int q[]={N-1-a,N-1-b,N-1-c,N-1-d};
    sort(q,q+4);
    int m=unique(q,q+4)-q;
    switch(m){
        case 1:ban1|=bit(q[0]);break;
        case 2:ban2[q[0]]|=bit(q[1]);break;
        case 3:ban3[q[0]][q[1]]|=bit(q[2]);break;
        case 4:ban4[q[0]][q[1]][q[2]]|=bit(q[3]);break;
    }
}
void extend(int level,Bits pool){
    histogram[level]++;
    while(pool){
        int k=id(pool);
        pool^=bit(k);
        Bits candidates=pool&allow[level][k];
        if(!candidates) {histogram[level+1]++; continue;}
        for(Bits t=candidates;t;t&=t-1){
            int i=id(t);
            Bits next=allow[level][i]&~ban3[k][i];
            for(int j=0;j<level;j++)next&=~ban4[prefix[j]][k][i];
            allow[level+1][i]=next;
        }
        prefix[level]=k;
        extend(level+1,candidates);
    }
}
int main(){
    const Pair loc[]={{18,1},{16,0},{8,11},{11,0}};
    string o="ABCD";
    do{
        for(int mask=0;mask<16;mask++) for(int mode=0;mode<2;mode++){
            vector<Pair> first[N],last[N];
            ban1=0;
            fill_n(ban2,N,0);
            for(auto& row:ban3)fill_n(row,N,0);
            for(auto& mat:ban4)for(auto& row:mat)fill_n(row,N,0);
            for(int a=0;a<N;a++) for(int b=0;b<N;b++){
                if(mode&&a==b) continue;
                int halves[2]={a,b};
                for(int i=0;i<4;i++){
                    auto [r,c]=loc[o[i]-'A'];
                    if((1<<i)&mask) swap(r,c);
                    int x=halves[1-i%2];
                    int& y=halves[i%2];
                    y=(y+x*x+2*x*r+r*r+c)%N;
                }
                if(halves[0]==halves[1])bad(a,b,a,b);
                first[halves[0]].emplace_back(a,b);
                last[halves[1]].emplace_back(a,b);
            }
            for(int i=0;i<N;i++)for(auto [a,b]:last[i]) for(auto [c,d]:first[i])
                if(!mode||b!=c)bad(a,b,c,d);
            for(int i=0;i<N;i++)allow[0][i]=~ban2[i];
            fill_n(histogram,N+1,0);
            extend(0,(bit(N)-1)&~ban1);
            cout<<o<<'-'<<mask<<'-'<<mode;
            for(auto count:histogram){if(!count) break;cout<<' '<<count;}
            cout<<endl;
        }
    }while(next_permutation(o.begin(),o.end()));
}
