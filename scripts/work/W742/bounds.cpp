// Minimum numbers spent in every segment, conditioned on letter sizes.
// The unobserved (or already complete) names can absorb any slack.
// This envelope is a relaxation, used only for refutation.
#include <cstdint>
#include <vector>
#include <algorithm>
using namespace std;
using List=vector<int>;
extern "C" int lower(int L,int slack,int active,int variants,int *rows,int *answer){
    int w=L+1;
    vector<vector<List>> choices(active); // choices[name][size]
    vector<List> costs(active);
    for(int k=0;k<variants;k++){
        int id=*rows++,add=*rows++,n=*rows++;
        List dist(w*w);
        for(int i=0;i<w;i++)for(int j=0;j<w;j++)dist[i*w+j]=max(0,j-i);
        for(int e=0;e<n;e++){
            int i=*rows++,j=*rows++,q=*rows++;
            dist[i*w+j]=min(dist[i*w+j],q);
            dist[j*w+i]=min(dist[j*w+i],-q);
        }
        for(int a=0;a<w;a++)for(int i=0;i<w;i++){
            int temp=dist[i*w+a];
            for(int j=0;j<w;j++)
                dist[i*w+j]=min(dist[i*w+j],temp+dist[a*w+j]);
        }
        if(dist[0]<0)return -1;
        costs[id].push_back(add);
        choices[id].push_back(std::move(dist));
    }
    int diff=0;
    for(int i=0;i<L;i++)for(int j=0;j<L;j++)if(j!=i){
        int dp[83]={};
        for(int x=0;x<active;x++){
            int next[83];
            fill_n(next,slack+1,999);
            for(unsigned k=0;k<choices[x].size();k++){
                auto &d=choices[x][k];
                int z=(i>j?d[L]:0)-d[j*w+i];
                for(int s=costs[x][k];s<=slack;s++)
                    next[s]=min(next[s],dp[s-costs[x][k]]+z);
            }
            copy_n(next,slack+1,dp);
        }
        int width=(j-i+L)%L;
        if(dp[slack]>width+diff){
            diff=dp[slack]-width;
            answer[0]=i;answer[1]=j;answer[2]=dp[slack];
        }
    }
    return diff;
}
