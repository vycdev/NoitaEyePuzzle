// Independent projected rank test. Every triple of successive identical
// signs must straddle a boundary. A cut works iff it separates all triples.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <algorithm>
using namespace std;
struct Triple{int b,x,y;};
Triple occurrences[83][200];
int count3[83],prefix[9][150][83],pool[8],cap,tickets;
uint32_t allowed[32][150][150];
int evaluate(int k){
    int L=k*tickets, masks[9], required=0;
    fill(masks,masks+9,(1<<L)-1);
    for(int i=0;i<k;i++){
        int a=pool[i];
        for(int j=0;j<count3[a];j++){
            auto [b,x,y]=occurrences[a][j];
            int lo=0,hi=0;
            for(int t=0;t<k;t++){
                lo+=prefix[b][x][pool[t]];
                hi+=prefix[b][y][pool[t]];
            }
            masks[b]&=allowed[L][lo][hi];
            if(!masks[b])return -1;
            if(!(masks[b]&1))required|=1<<b;
        }
    }
    return required;
}
void visit(int k,int a,uint64_t code){
    for(int x=a;x<83;x++){
        pool[k]=x;
        int reset=evaluate(k+1);
        if(reset<0)continue;
        uint64_t row=(code<<7)|(x+1);
        uint64_t value=(uint64_t(reset)<<54)|row;
        fwrite(&value,8,1,stdout);
        if(k+1<cap)visit(k+1,x+1,row);
    }
}
int main(){
    scanf("%d%d",&cap,&tickets);
    assert(cap<=7 && tickets*cap<31);
    for(int b=0;b<9;b++){
        int l,pos[83][150],n[83]={};scanf("%d",&l);assert(l<150);
        for(int i=0;i<l;i++){
            int a;scanf("%d",&a);
            copy(n,n+83,prefix[b][i]);
            int j=n[a]++;
            pos[a][j]=i;
            if(j>=tickets)occurrences[a][count3[a]++]={b,pos[a][j-tickets],i};
        }
    }
    for(int L=1;L<=cap*tickets;L++)
        for(int i=0;i<150;i++)for(int j=i;j<150;j++)
            for(int s=0;s<L;s++)if((i+s)/L!=(j+s)/L)allowed[L][i][j]|=1<<s;
    visit(0,0,0);
}
