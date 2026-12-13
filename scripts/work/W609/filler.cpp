#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
using namespace std;
using F=array<int,83>;
using Cost=array<int,3>;
using Key=array<int,6>;
constexpr Key key={9,10,16,23,24,25};
int n[9],y[9][136],w[3]={30,45,56};
F bins[26][6];
void minimize(Cost& out,const F& f){
    int hist[128]={},hi=0;
    for(int count:f){
        assert(count>=0&&count<128);
        hist[count]++;
        hi=max(count,hi);
    }
    int total=0,m=0,i=0;
    for(int j=0;j<=hi;j++){
        m+=hist[j];total+=hist[j]*j;
        while(i<3&&m>=83-w[2-i]){
            out[2-i]=min(out[2-i],total-(m-83+w[2-i])*j);
            i++;
        }
    }
}
void enumerate(Cost& best,const F& prior,int a,int step,int rem){
    for(auto& col:bins[a]){
        F f;
        for(int i=0;i<83;i++)f[i]=prior[i]+col[i];
        if(rem==1)minimize(best,f);
        else enumerate(best,f,(a+step)%26,step,rem-1);
    }
}
void print(Cost c){for(int v:c)printf(" %d",v);}
void robust(){
    Key perm={0,1,2,3,4,5};
    do{
        bool id=true,cycles=true;
        for(int i=0;i<6;i++){
            id&=(perm[i]==i);
            cycles&=(perm[i]!=i&&perm[perm[perm[i]]]==i);
        }
        if(!id&&!cycles)continue;
        for(int sign:{1,-1}){
            for(auto& row:bins)for(auto& f:row)f.fill(0);
            for(int j=0;j<9;j++)for(int init=0;init<6;init++){
                int phase=init;
                for(int a=0;a+26<=n[j];a+=26){
                    for(int t=0;t<26;t++)bins[t][init][(y[j][a+t]-sign*key[phase]+83)%83]++;
                    phase=perm[phase];
                }
            }
            for(int v:perm)printf("%d",v);
            printf(" %d",sign);
            for(int step:{1,5})for(int a=0;a<26;a++){
                Cost best={1024,1024,1024};
                enumerate(best,F{},a,step,5);
                print(best);
            }
            puts("");
        }
    }while(next_permutation(perm.begin(),perm.end()));
}
void pieces(){
    // Any gather order and any orientation of nonsingletons.
    Key p={0,1,2,3,4,5};
    Cost best[48];for(auto& c:best)c.fill(1024);
    do{
        for(int mask=0;mask<8;mask++){
            F count[48]={};
            for(int j=0;j<9;j++)for(int a=0;a<n[j];a+=26){
                int t=a;
                for(int idx:p){
                    int b=idx?key[idx-1]+1:0,e=min(n[j]-a,key[idx]+1);
                    bool rev=mask&(idx==0?1:idx==2?2:idx==3?4:0);
                    for(int k=b;k<e;k++,t++){
                        int s=a+(rev?b+e-1-k:k);
                        int h=0;
                        for(int sign:{1,-1})for(int clock:{s,s-a,t,t-a})
                            for(int r=0;r<6;r++)
                                count[h++][(y[j][t]+83-sign*key[(clock+r)%6])%83]++;
                    }
                }
                assert(t==min(a+26,n[j]));
            }
            for(int i=0;i<48;i++)minimize(best[i],count[i]);
        }
    }while(next_permutation(p.begin(),p.end()));
    for(auto c:best)print(c);
    puts("");
}
int main(){
    for(int j=0;j<9;j++){
        if(scanf("%d",n+j)!=1||n[j]>136)return 1;
        for(int i=0;i<n[j];i++)if(scanf("%d",y[j]+i)!=1)return 2;
    }
    pieces();robust();
}
