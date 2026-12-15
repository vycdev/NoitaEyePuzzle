// Alternate texts relative to one unedited reference. Two paths, verified
// position by position. Output one whole body and one equality flag per edit.
#include <algorithm>
#include <cassert>
#include <cstring>

namespace {
constexpr int N=83;
using B=unsigned char;
}

extern "C" int alternatives(const B *text,int n,int start,const B *D,const B *slot,
                            int A,const B *moves,const B *observed,B *words,B *flags) {
    B deck[151][N], base[150], inverse[30][N];
    for(int z=0;z<A;z++) for(int k=0;k<N;k++) inverse[z][moves[N*z+k]]=k;
    std::memcpy(deck[0],D,N);
    for(int t=0;t<n;t++){
        int z=text[t];
        base[t]=deck[t][slot[z]];
        for(int k=0;k<N;k++) deck[t+1][k]=deck[t][moves[N*z+k]];
    }
    int num=0;
    for(int t=start+10;t<=start+33;t++) for(int z=0;z<A;z++) {
        if(z==text[t]) continue;
        B *alt=words+num*n;
        std::memcpy(alt,base,t);
        alt[t]=deck[t][slot[z]];
        assert(alt[t]!=base[t]);
        // Any suffix reads map by the same permutation between the two
        // decks immediately after the changed letter.
        B rename[N];
        for(int k=0;k<N;k++) rename[deck[t+1][k]]=deck[t][moves[N*z+k]];
        for(int j=t+1;j<n;j++) alt[j]=rename[base[j]];
        // Independent card positions, apply every later move explicitly.
        B pos[N];
        for(int k=0;k<N;k++) pos[deck[t][k]]=k;
        for(int j=t;j<n;j++){
            int u=(j==t?z:text[j]);
            assert(pos[alt[j]]==slot[u]);
            for(auto &s:pos) s=inverse[u][s];
        }
        int f[N],g[N];
        std::fill_n(f,N,-1);
        std::fill_n(g,N,-1);
        bool match=true;
        for(int j=0;j<n;j++){
            int x=alt[j],y=observed[j];
            if(f[x]!=g[y]) {match=false;break;}
            f[x]=g[y]=j;
        }
        flags[num++]=match;
    }
    return num;
}
