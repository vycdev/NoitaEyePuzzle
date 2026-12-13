// Read payload ranks only. Emit one line of 3 x 8 run maxima per cut set.
// No candidate plaintext or alternative cut selection.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <vector>
using namespace std;
using K=array<int,6>;
const K given={9,10,16,23,24,25};
int body[9][140], n[9];
struct Route{
    int dest[27][26];
    Route(K k, bool stable) {
        vector<pair<int,int>> pairs;
        int a=0;
        for(int b:k){
            pairs.emplace_back(stable?b-a+1:-b,b);
            a=b+1;
        }
        sort(pairs.begin(),pairs.end());
        for(int len=1;len<=26;len++){
            int t=0;
            for(auto q:pairs){
                int b=q.second;
                auto it=find(k.begin(),k.end(),b);
                int start=(it==k.begin()?0:it[-1]+1);
                for(int s=min(len-1,b);s>=start;s--)dest[len][s]=t++;
            }
            assert(t==len);
        }
    }
};
void run(const Route& route,K offsets){
    int best[4]={};
    for(int j=0;j<9;j++){
        int streak[4]={};
        for(int a=0;a<n[j];a+=26){
            int m=min(26,n[j]-a);
            for(int i=0;i<m;i++){
                int t=a+route.dest[m][i], y=body[j][t];
                int x=offsets[(a+i)%6],z=offsets[t%6];
                int v[4]={y-x+83,y+x,y-z+83,y+z};
                for(int h=0;h<4;h++){
                    streak[h]=(v[h]%83<30)?streak[h]+1:0;
                    best[h]=max(best[h],streak[h]);
                }
            }
        }
    }
    for(int x:best)printf("%d ",x);
}
int main(){
    for(int j=0;j<9;j++){
        if(scanf("%d",n+j)!=1||n[j]>140)return 1;
        for(int t=0;t<n[j];t++)if(scanf("%d",body[j]+t)!=1)return 2;
    }
    Route rev(given,false),original(given,true);
    for(int a=0;a<21;a++)for(int b=a+1;b<22;b++)
    for(int c=b+1;c<23;c++)for(int d=c+1;d<24;d++)for(int e=d+1;e<25;e++){
        K k={a,b,c,d,e,25};
        Route sorted(k,true);
        run(rev,k);run(sorted,k);
        run(rev,given);run(sorted,given);
        run(rev,k);run(original,k);
        puts("");
    }
}
