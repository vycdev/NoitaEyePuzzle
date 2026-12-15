#pragma once
#include "practice.h"
#include <chrono>
using Wide=__int128_t;
constexpr i64 DEN=18243322852036555LL;
constexpr int NW=10;
constexpr int NC=41*83;
using Word=uint64_t;
struct Bits{
    Word v[NW]{};
    void set(int j){v[j>>6]|=Word(1)<<(j&63);}
    bool operator<(const Bits& o) const{
        return lexicographical_compare(v,v+NW,o.v,o.v+NW);
    }
};
struct Cut{
    int id;
    int b()const{return id/NC;}
    int slot(int x)const{return ((1+(id%NC)/83)*x+id%83)%83;}
    Perm transform(const Perm& P)const{
        Perm q;
        for(int i=0;i<N;i++)q[slot(i)]=P[i];
        return q;
    }
};
void number(Wide v){
    if(v<0){cout<<"-";v=-v;}
    if(v>=10)number(v/10);
    cout<<int(v%10);
}
struct Top{
    Wide val=-(Wide(1)<<100);
    int id=-1,ties=0;
    void put(int m,Wide x){
        if(x>val){val=x;id=m;ties=0;}
        ties+=x==val;
    }
    void show() const{
        number(val);cout<<" "<<id<<" "<<ties<<" ";
    }
};
Wide scalar(const Nine& rows,const Bases& B,int id){
    auto P=Cut{id}.transform(B[id/NC]);
    auto pos=inverse(P);
    Wide value=0;
    for(int d=2;d<=12;d+=2){
        int n=0,h=0,g=0,j=0;
        for(auto& row:rows){
            int balance=0;
            auto sign=[&](int t){return pos[row[t]]<41?1:-1;};
            for(int t=51;t<51+d;t++)balance+=sign(t);
            for(int t=51;t+d<int(row.size());t++){
                ++n;
                h+=balance==0;
                g+=row[t]==row[t+d];
                j+=!balance && row[t]==row[t+d];
                balance+=sign(t+d)-sign(t);
            }
        }
        assert(DEN%n==0);
        value+=Wide(n*j-g*h)*(DEN/n);
    }
    return value;
}

// Pack raw c51 onward. Valid masks exclude intervals that cross a panel edge.
struct Packed{
    Bits glyph[83],valid[6],equal[6];
    i64 weight[6];
    Packed(const Nine& rows){
        int k=0;
        int n[6]{},g[6]{};
        for(auto& row:rows)for(int t=51;t<int(row.size());t++,k++){
            glyph[row[t]].set(k);
            for(int z=0;z<6;z++){
                int u=t+2*z+2;
                if(u>=int(row.size()))break;
                n[z]++;valid[z].set(k);
                if(row[t]==row[u]){g[z]++;equal[z].set(k);}
            }
        }
        assert(k==577);
        for(int i=0;i<6;i++)weight[i]=(DEN/n[i])*g[i];
    }
    Wide score(const Bits& plus)const{
        int hs[6]{},js=0;
        // Counts across consecutive pairs in four bit planes. Compare with
        // d/2 for each d. Use bits of the next word at a machine-word seam.
        for(int j=0;j<NW;j++){
            Word x=plus.v[j],y=j+1<NW?plus.v[j+1]:0;
            Word lo=0,hi=0,c=0,d=0;
            #pragma clang loop unroll(full)
            for(int z=0;z<6;z++){
                Word b=(x>>1)|(y<<63);
                Word u=x^b,v=x&b;
                Word r=(u&lo)|v;
                lo^=u;
                Word s=hi&r;
                hi^=r;
                d|=c&s;
                c^=s;
                Word hit=valid[z].v[j]&~d&((z+1)&1?lo:~lo)&((z+1)&2?hi:~hi)&((z+1)&4?c:~c);
                hs[z]+=__builtin_popcountll(hit);
                js+=__builtin_popcountll(hit&equal[z].v[j]);
                x=(x>>2)|(y<<62); y>>=2;
            }
        }
        Wide value=Wide(js)*DEN;
        for(int i=0;i<6;i++)value-=Wide(hs[i])*weight[i];
        return value;
    }
};
Top scan(const Nine& rows,const Bases& B,int gen,Wide& value,bool check){
    Packed pack(rows);
    Top top;
    for(int b=0;b<2;b++)for(int a=1;a<=41;a++){
        int id=b*NC+(a-1)*83;
        auto P=Cut{id}.transform(B[b]);
        Bits plus;
        for(int i=0;i<41;i++){
            auto& add=pack.glyph[P[i]];
            for(int j=0;j<NW;j++)plus.v[j]|=add.v[j];
        }
        for(int offset=0;offset<N;offset++){
            // Increasing b removes original residue 40-b and adds 82-b.
            auto v=pack.score(plus);
            int m=id+offset;
            if(check)assert(v==scalar(rows,B,m));
            if(m==gen)value=v;
            top.put(m,v);
            auto &lose=pack.glyph[P[(123-offset)%83]],&gain=pack.glyph[P[82-offset]];
            for(int j=0;j<NW;j++)plus.v[j]^=lose.v[j]^gain.v[j];
        }
    }
    assert(top.val==scalar(rows,B,top.id));
    if(gen>=0)assert(value==scalar(rows,B,gen) && value<=top.val);
    return top;
}
void aliases(const Bases& B){
    set<Bits> masks;
    for(int i=0;i<2*NC;i++){
        auto P=Cut{i}.transform(B[i/NC]);
        Bits bits;
        for(int j=0;j<41;j++)bits.set(P[j]);
        assert(masks.insert(bits).second);
    }
    for(auto& p:B)for(int t=0;t<2;t++){
        Bits bits;
        for(int i=0;i<83;i++)if(t?i<41:i%2)bits.set(p[i]);
        assert(masks.count(bits));
    }
}
