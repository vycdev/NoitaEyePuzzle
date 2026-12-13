#include <algorithm>
#include <cassert>
#include <cstdlib>
using namespace std;
// Difference from the target in the number of types at or above each frequency.
// Adding a copy changes exactly one threshold.
extern "C" void inventory(int n,int *x,int m,int *y,int *out){
    int d[151]={},fy[83]={},fx[4096]={};
    int target=0;
    for(int j=0;j<m;j++)d[++fy[y[j]]]--;
    target=-d[1];
    int cost=m;
    for(int j=0;j<n;j++){
        assert(x[j]>=0 && x[j]<4096);
        if(j>=m){
            int &v=d[fx[x[j-m]]--];
            cost+=v>0?-1:1;
            --v;
        }
        int &v=d[++fx[x[j]]];
        cost+=v<0?-1:1;
        ++v;
        if(j+1<m)continue;
        int i=j+1-m;
        assert(cost%2==0);
        out[2*i]=target+d[1];
        out[2*i+1]=cost/2;
    }
}
// Rebuild each window from scratch, list positive multiplicities in
// descending order and sum the deviations. Include all distinct types.
extern "C" int audit(int n,int *x,int m,int *y,int *out){
    int wire[150]={};
    for(int j=0;j<m;j++)wire[y[j]]++;
    sort(wire,wire+150,[](int a,int b){return a>b;});
    int freq[4096]={},seen[4096]={};
    for(int i=0;i+m<=n;i++){
        int hist[151]={},top=0,distinct=0;
        for(int j=i;j<i+m;j++){
            int t=x[j];
            if(seen[t]!=i+1){
                seen[t]=i+1;
                freq[t]=0;
                distinct++;
            }
            hist[freq[t]]--;
            hist[++freq[t]]++;
            top=max(top,freq[t]);
        }
        int k=0,total=0;
        for(int j=top;j>=1;j--)for(int q=0;q<hist[j];q++)total+=abs(j-wire[k++]);
        while(k<150 && wire[k])total+=wire[k++];
        if(distinct!=out[2*i] || total!=2*out[2*i+1])return 0;
    }
    return 1;
}
