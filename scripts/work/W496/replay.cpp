// Track a card from its reset position through preceding shuffles and swaps.
#include <cstdint>
#include <cstdio>
#include <algorithm>
#include <cassert>
constexpr int n=83;
using U=unsigned char;
int input(){int x;assert(scanf("%d",&x)==1);return x;}
int main(int argc,char **){
    U b[n],pos[n],glyph[9][26],depth[9][9]={};
    for(auto &x:b) x=input();
    for(int i=0;i<n;++i)pos[input()]=i;
    for(auto &wire:glyph)for(auto &x:wire)x=input();
    for(int k=0;k<36;++k){
        int i=input(),j=input();
        depth[i][j]=input();
    }
    for(int i=-1;i<n;++i)for(int j=i+1;j<(i==-1?1:n);++j){
        if(i>=0)std::swap(b[i],b[j]);
        U inv[n],r[9][26],used[n]={};
        for(int k=0;k<n;++k)inv[b[k]]=k;
        int distinct=0;
        bool pair=true;
        for(int p=0;p<9;++p){
            for(int t=0;t<26;++t){
                U x=pos[glyph[p][t]];
                for(int k=0;k<t;++k){
                    x=inv[x];
                    if(x==0)x=r[p][k];
                    else if(x==r[p][k])x=0;
                }
                r[p][t]=inv[x];
                distinct+=!used[inv[x]];
                used[inv[x]]=1;
            }
            for(int q=0;q<p;++q){
                int k=1;
                while(k<26 && r[p][k]==r[q][k])++k;
                pair &= (r[p][0]!=r[q][0] && k==1+depth[q][p]);
            }
        }
        int stage=!pair?0:distinct>27?1:used[0]||used[inv[0]]?2:3;
        if(argc>1 && stage==3){
            for(int p=0;p<9;++p){
                U deck[n],next[n];
                for(int k=0;k<n;++k)deck[pos[k]]=k;
                for(int t=0;t<26;++t){
                    for(int k=0;k<n;++k)next[k]=deck[b[k]];
                    std::swap(next[0],next[r[p][t]]);
                    assert(next[0]==glyph[p][t]);
                    std::copy(next,next+n,deck);
                }
            }
        }
        putchar(stage);
        if(stage==3)fwrite(r,1,sizeof r,stdout);
        if(i>=0)std::swap(b[i],b[j]);
    }
}
