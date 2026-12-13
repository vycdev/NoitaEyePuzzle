// Pigeonhole join over all synthetic development starts. Hash collisions add
// comparisons only. Exact equality and Hamming distance are always rechecked.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <cassert>
#include <vector>
#include <array>
#include <ctime>
using namespace std;
using B=unsigned char;
B emitted[64][97][29];
struct Item {
    uint64_t hash;
    int id;
    bool operator<(const Item& o)const {
        return hash!=o.hash?hash<o.hash:id<o.id;
    }
};
int main(int argc,char **argv){
    auto start=clock();
    int width=atoi(argv[1]),stride=atoi(argv[2]),blocks=width==97?5:3;
    for(int k=0;k<64;++k)for(int i=0;i<(width==17?24:width);++i)for(int x=0;x<29;++x){
        if(stride){
            emitted[k][i][x]=getchar();
        }else{
            int a=k/8+1,b=k%8+1,t=i+1,u=(x/2+a*(1+x%2)+t)%41;
            int v=x%2^((b*u+t)%41%2);
            emitted[k][i][x]=2*((u+b*v+a)%41)+v;
        }
    }
    int n;
    assert(fread(&n,4,1,stdin)==1);
    vector<array<B,97>> rows(n);
    assert(fread(rows.data(),97,n,stdin)==n);
    vector<Item> items(64*n);
    long long checked=0,close=0,collisions=0;
    for(int block=0;block<blocks;++block){
        vector<int> columns;
        for(int i=0;i<width;++i)if((stride?i%blocks:i*blocks/width)==block)columns.push_back(i);
        for(int k=0;k<64;++k)for(int j=0;j<n;++j){
            uint64_t hash=0;
            for(int i:columns)hash=hash*(stride?131:83)+emitted[k][i][rows[j][i]];
            items[k*n+j]={hash,k*n+j};
        }
        sort(items.begin(),items.end());
        for(int lo=0,hi;lo<items.size();lo=hi){
            hi=lo+1;
            while(hi<items.size() && items[lo].hash==items[hi].hash)++hi;
            if(hi-lo<2 || items[lo].id/n==items[hi-1].id/n)continue;
            for(int a=lo;a<hi;a++){
                int p=items[a].id/n,j=items[a].id%n;
                for(int b=hi-1;b>a;b--){
                    int q=items[b].id/n,l=items[b].id%n;
                    if(q==p)break;
                    if(++checked>500000000){puts("CAP comparisons");return 0;}
                    int d=0,flags=0;
                    for(int i=0;i<width;++i)
                        if(emitted[p][i][rows[j][i]]!=emitted[q][i][rows[l][i]]){
                            flags|=1<<(stride?i%blocks:i*blocks/width);
                            if(++d>=blocks)break;
                        }
                    if(d>=blocks)continue;
                    if(flags&(1<<block)){++collisions;continue;}
                    if((flags&((1<<block)-1))!=((1<<block)-1))continue;
                    if(++close>2000000){puts("CAP matches");return 0;}
                    if(width==17){
                        printf("H %d %d %d %d",p,q,j,l);
                        int missed=0;
                        for(int i=0;i<24 && missed<3;++i)
                            if(emitted[p][i][rows[j][i]]!=emitted[q][i][rows[l][i]]){
                                printf(" %d",i);++missed;
                            }
                        assert(missed==3);
                        puts("");
                    }else printf("H %d %d %d %d %d\n",p,q,j,l,d);
                }
            }
        }
        printf("D %d %lld %lld %lld %.6f\n",block,checked,close,collisions,double(clock()-start)/CLOCKS_PER_SEC);
        fflush(stdout);
    }
}
