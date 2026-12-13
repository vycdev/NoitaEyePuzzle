#include <cstdio>
#include <array>
#include <algorithm>
#include <cstdint>
#include <cassert>
using namespace std;
using Row=array<uint32_t,6>;
int key[]={9,10,16,23,24,25}, y[9][136],n[9];
Row allowed[83];
uint64_t counts[84];
const uint32_t all=(1u<<26)-1;
void visit(const Row& cur,int start,int depth){
    counts[depth]++;
    for(int x=start;x<83;x++){
        Row next;
        uint32_t ok=0;
        for(int i=0;i<6;i++)ok|=(next[i]=cur[i]&allowed[x][i]);
        if(ok==all)visit(next,x+1,depth+1);
    }
}
int main(){
    for(int j=0;j<9;j++){
        if(scanf("%d",n+j)!=1||n[j]>136)return 1;
        for(int i=0;i<n[j];i++)if(scanf("%d",y[j]+i)!=1)return 2;
    }
    Row full;full.fill(all);
    array<int,6> perm={0,1,2,3,4,5};
    do{
        bool id=true,cycles=true;
        for(int i=0;i<6;i++){
            id&=(perm[i]==i);
            cycles&=(perm[i]!=i&&perm[perm[perm[i]]]==i);
        }
        if(!id&&!cycles)continue;
        for(int sign:{1,-1}){
            fill(begin(allowed),end(allowed),full);
            for(int j=0;j<9;j++)for(int init=0;init<6;init++){
                int phase=init;
                for(int a=0;a+26<=n[j];a+=26){
                    for(int t=0;t<26;t++){
                        int x=(y[j][a+t]-sign*key[phase]+83)%83;
                        allowed[x][init]&=~(1u<<t);
                    }
                    phase=perm[phase];
                }
            }
            fill(begin(counts),end(counts),0);
            visit(full,0,0);
            for(auto u:perm)printf("%d",u);
            printf(" %d",sign);
            for(int i=0;i<=83;i++){
                printf(" %llu",(unsigned long long)counts[i]);
                if(!counts[i])break;
            }
            puts("");
        }
    }while(next_permutation(perm.begin(),perm.end()));
}
