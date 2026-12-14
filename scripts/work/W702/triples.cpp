// Fixed 9 panels, at most 2048 cells, 83 labels, at most 30 groups.
// Each row in labels_to_groups defines one full partition of the labels.
#include <cstdint>
#include <algorithm>
#include <array>
#include <vector>

using U8 = uint8_t;
using Pair = std::array<int,36>;

struct Windows {
    int count=0;
    int panel[2048], base[2048];
    const U8 *x;
    Windows(const U8 *wire, const int *length): x(wire) {
        for(int p=0,k=0;p<9;k+=length[p++])
            for(int i=0;i<length[p]-2;i++){
                panel[count]=p;
                base[count++]=k+i;
            }
    }
};

// Direct comparison. Index by middle group, then check endpoints separately.
// Only insert windows from finished panels into the linked lists.
static Pair direct(const U8 *wire, const int *length, const U8 *group){
    Pair out{};
    int head[30], next[2048], id[2048];
    std::fill_n(head,30,-1);
    for(int p=0,b=0;p<9;b+=length[p++]){
        for(int i=b+1;i<b+length[p]-1;i++){
            int u=wire[i-1],v=wire[i],w=wire[i+1];
            for(int j=head[group[v]];j!=-1;j=next[j]){
                if(wire[j]==v || wire[j-1]==u || wire[j+1]==w) continue;
                if(group[wire[j-1]]==group[u] && group[wire[j+1]]==group[w]){
                    int a=id[j];
                    ++out[a*(17-a)/2+p-a-1];
                }
            }
        }
        for(int i=b+1;i<b+length[p]-1;i++){
            int &ptr=head[group[wire[i]]];
            id[i]=p;
            next[i]=ptr;
            ptr=i;
        }
    }
    return out;
}

// Alternative count. Index by complete group triple. Count eight intersections,
// then use inclusion-exclusion. No raw-coordinate prefilter here.
static Pair inclusion(const Windows &win, const U8 *g, int *head) {
    int index[9][9]{}, next[2048], key[2048];
    int term[8][36]{};
    for(int i=0,k=0;i<9;i++)
        for(int j=i+1;j<9;j++) index[i][j]=k++;
    for(int i=0;i<win.count;i++){
        const U8 *x=win.x+win.base[i];
        key[i]=900*g[x[0]]+30*g[x[1]]+g[x[2]];
        int &node=head[key[i]];
        for(int j=node;j!=-1;j=next[j]){
            if(win.panel[i]==win.panel[j]) continue;
            const U8 *y=win.x+win.base[j];
            int k=index[win.panel[j]][win.panel[i]];
            int mask=(x[0]==y[0])+2*(x[1]==y[1])+4*(x[2]==y[2]);
            for(int sub=mask;sub;sub=(sub-1)&mask) ++term[sub][k];
            ++term[0][k];
        }
        next[i]=node;
        node=i;
    }
    for(int i=0;i<win.count;i++) head[key[i]]=-1;
    Pair out{};
    for(int k=0;k<36;k++)
        out[k]=term[0][k]-term[1][k]-term[2][k]-term[4][k]
             +term[3][k]+term[5][k]+term[6][k]-term[7][k];
    return out;
}

extern "C" int score(int n,const U8 *wire,const int *length,
                     const U8 *labels_to_groups,int *ans,int verify){
    Windows win(wire,length);
    std::vector<int> head(27000,-1);
    for(int b=0;b<n;b++){
        auto g=labels_to_groups+83*b;
        Pair counts=inclusion(win,g,head.data());
        if(verify && counts!=direct(wire,length,g)) return b;
        std::copy(counts.begin(),counts.end(),ans+36*b);
    }
    return -1;
}
