// No charts or text search. Aggregate class-count bounds over all complete starts.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <vector>
using namespace std;

int main(){
    for(int view=0;view<6;view++){
        vector<vector<int>> book(50);
        for(auto &r:book){
            int n;
            if(scanf("%d",&n)!=1)return 1;
            r.resize(n);
            for(int &x:r)if(scanf("%d",&x)!=1)return 1;
        }
        for(int p=0;p<18;p++){
            int length;
            if(scanf("%d",&length)!=1)return 1;
            int m=length/2;
            vector<int> want(m),prev(m,-1),mult(m),bestC(m);
            for(int i=0;i<m;i++){
                if(scanf("%d",&want[i])!=1)return 1;
                for(int j=0;j<i;j++)if(want[j]==want[i])prev[i]=j;
            }
            // Scan interleaved start parities from the original pair tape.
            vector<int> stamp(6889,-1),bestP(6889);
            vector<int> hist(m+1,0);
            int windows=0;
            for(auto &r:book)for(int start=0;start+length<=int(r.size());start++){
                windows++;
                int lossC=m,lossP=m;
                fill(bestC.begin(),bestC.end(),0);
                for(int i=0;i<m;i++){
                    int x=r[start+2*i];
                    // Multiplicity of the joint (cipher class, source class).
                    int j=prev[i];
                    while(j>=0 && r[start+2*j]!=x)j=prev[j];
                    mult[i]=(j==-1?1:1+mult[j]);
                    if(mult[i]>bestC[want[i]]){
                        bestC[want[i]]=mult[i];
                        lossC--;
                    }
                    if(stamp[x]!=windows){stamp[x]=windows;bestP[x]=0;}
                    if(mult[i]>bestP[x]){
                        bestP[x]=mult[i];
                        lossP--;
                    }
                }
                hist[max(lossP,lossC)]++;
            }
            printf("%d",windows);
            for(int x:hist)printf(" %d",x);
            puts("");
        }
    }
}
