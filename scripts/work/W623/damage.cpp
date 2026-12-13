#include <cstdio>
#include <cassert>
#include <algorithm>
#include <ctime>
#include <array>
using namespace std;
constexpr int sizes[]={98,102,117,101,136,123,118,119,113};
constexpr int inf=100000;
using Row=array<int,83>;
using Table=array<Row,21>;
unsigned char parent[1100][21][83];
int wire[1100],rankAt[1100];
int forward(){
    Table prev;
    for(auto &r:prev){r.fill(-inf);r[66]=0;}
    int base=0;
    for(int len:sizes){
        // Compress all unchanged prefix cells and reset to position 24.
        for(int k=0;k<=20;k++){
            int old=base?prev[k][wire[base-1]]:0;
            prev[k].fill(-inf); prev[k][wire[base+24]]=old;
        }
        for(int i=base+25;i<base+len;i++){
            int z=rankAt[i];
            Table next;
            for(int k=0;k<=20;k++){
                if(!k)next[k].fill(-inf);
                else{
                    auto &p=prev[k-1];
                    int a=max_element(p.begin(),p.end())-p.begin(),b=(a+1)%83;
                    for(int j=0;j<83;++j)if(j!=a && p[j]>p[b])b=j;
                    next[k].fill(p[a]);next[k][a]=p[b];
                    fill(parent[i][k],parent[i][k]+83,a);
                    parent[i][k][a]=b;
                }
                for(int j=0;j<83;j++){
                    int y=z+(z>=j);
                    if(next[k][y]<=prev[k][j]){
                        next[k][y]=prev[k][j];parent[i][k][y]=j;
                    }
                }
                for(int y=0;y<83;y++) next[k][y]+=(wire[i]!=y);
            }
            prev=next;
        }
        base+=len;
    }
    int score=prev[20][wire[base-1]];
    int budget=20,edited[1100];
    copy(wire,wire+base,edited);
    for(int j=8;j>=0;--j){
        int lo=base-sizes[j];
        for(int i=base-1;i>=lo+25;--i){
            int y=edited[i],p=parent[i][budget][y];
            assert(p!=y && p<83);
            edited[i-1]=p;
            budget-=rankAt[i]!=y-(y>p);
        }
        assert(edited[lo+24]==wire[lo+24]);
        base=lo;
    }
    printf("%d %d ",score,20-budget);
    for(int i=0;i<1027;i++)putchar(33+edited[i]);
    putchar('\n');
    return score;
}
int backward(){
    int future[21]={},base=1027;
    for(int j=8;j>=0;j--){
        Table older;
        int n=sizes[j];
        for(int k=0;k<=20;k++){
            older[k].fill(-inf);
            older[k][wire[base-1]]=future[k];
        }
        for(int i=base-1;i>=base-n+25;--i){
            Table next;
            Row changed;
            changed.fill(-inf);
            for(int k=0;k<=20;k++){
                auto &gain=older[k];
                for(int y=0;y<83;y++) gain[y]+=y!=wire[i];
                int best=-inf;
                for(int x=0;x<83;x++){
                    int same=rankAt[i]+(x<=rankAt[i]);
                    next[k][x]=max(gain[same],changed[x]);
                    changed[x]=best;best=max(best,gain[x]);
                }
                best=-inf;
                for(int x=82;x>=0;--x){
                    changed[x]=max(changed[x],best);best=max(best,gain[x]);
                }
            }
            older=next;
        }
        base-=n;
        for(int k=0;k<=20;k++)future[k]=older[k][wire[base+24]];
    }
    return future[20];
}
int main(){
    auto start=clock();
    int c;
    while((c=getchar())!=EOF){
        wire[0]=c;
        for(int i=1;i<1027;i++) {
            wire[i]=getchar();assert(wire[i]>=0);
            rankAt[i]=wire[i]-(wire[i]>wire[i-1]);
        }
        int a=forward(),b=backward();
        assert(a==b);
    }
    printf("%.6f\n",double(clock()-start)/CLOCKS_PER_SEC);
}
