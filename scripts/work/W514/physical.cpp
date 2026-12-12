// Independent full shuffle and linear scan. No inverse or card-path recurrence.
#include <cstdio>
#include <cassert>
#include <algorithm>
using U=unsigned char;
int main(){
    U base[83],reset[83],w[9][26],depth[9][9]={};
    assert(fread(base,1,83,stdin)==83);
    assert(fread(reset,1,83,stdin)==83);
    assert(fread(w,1,sizeof w,stdin)==sizeof w);
    for(int i=0;i<36;i++){
        int a=getchar(),b=getchar();
        depth[a][b]=getchar();
    }
    for(int a=-1;a<82;a++)for(int b=a+1;b<(a<0?1:83);b++){
        if(a>=0)std::swap(base[a],base[b]);
        U r[9][26],seen[83]={};
        bool valid=true,forbidden=false;
        for(int p=0;p<9&&valid;p++){
            U d[2][83];
            std::copy(reset,reset+83,d[0]);
            for(int t=0;t<26;t++){
                U *old=d[t%2],*next=d[1-t%2];
                for(int k=0;k<83;k++)next[k]=old[base[k]];
                int site=std::find(next,next+83,w[p][t])-next;
                assert(site<83);
                r[p][t]=site;
                seen[site]=1;
                forbidden |= site==0||base[site]==0;
                std::swap(next[site],next[0]);
                for(int q=0;q<p;q++){
                    if(!t||t<=depth[q][p]+1)
                        valid &= (r[q][t]==site)==(t>0&&t<=depth[q][p]);
                }
                if(!valid)break;
            }
        }
        int stage=!valid?0:std::count(seen,seen+83,1)>27?1:forbidden?2:3;
        putchar(stage);
        if(stage==3)fwrite(r,1,sizeof r,stdout);
        if(a>=0)std::swap(base[a],base[b]);
    }
}
