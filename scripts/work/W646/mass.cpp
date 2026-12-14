// Largest subtrees first. Count trails from the end back to the current point.
#include <iostream>
#include <cassert>
#include <vector>
#include <algorithm>
#include <queue>
#include <string>
#include <ctime>
using namespace std;
using ll=long long;
using big=__int128_t;
// Adapted from W614. W646 panel counts can exceed signed 64 bits.
string decimal(big v){
    if(v<10)return string(1,'0'+int(v));
    return decimal(v/10)+char('0'+int(v%10));
}
struct Reverse{
    int edge[83][83]={},out[83]={},row[140],n;
    vector<int> dest[83],prev[83];
    Reverse(int len):n(len){
        for(int i=0;i<n;i++){
            cin>>row[i];if(i==0)continue;
            int x=row[i-1],y=row[i];
            if(edge[y][x]++==0){dest[x].push_back(y);prev[y].push_back(x);}
            out[y]++;
        }
    }
    void alter(int x,int y,int sign){
        edge[y][x]+=sign;
        out[y]+=sign;
    }
    big count(int root,int left){
        if(!left)return root==row[n-1];
        if(!out[row[n-1]])return 0;
        int label[83],sole[83],sz=0;
        big fac=1,divisor=1,prod=1;
        label[root]=-1;
        for(int y=0;y<83;y++)if(out[y]){
            if(y!=root){
                if(out[y]>1){label[y]=sz++;prod*=out[y];}
                else{
                    for(int x:prev[y])if(edge[y][x])sole[y]=x;
                }
            }
            for(int j=out[y]-(y!=root);j>1;j--)fac*=j;
            for(int x:prev[y])for(int j=edge[y][x];j>1;j--)divisor*=j;
        }
        assert(fac<(big(1)<<62) && prod<(big(1)<<62));
        // Contract one-exit vertices. A forced cycle cannot reach root.
        for(int y=0;y<83;y++)if(out[y]==1 && y!=root){
            int x=sole[y],h=0;
            while(x!=root && out[x]==1){
                if(++h>83)return 0;
                x=sole[x];
            }
            assert(x==root||out[x]>=2);
            label[y]=label[x];
        }
        ll matrix[83][83];
        for(int i=0;i<sz;i++)fill(matrix[i],matrix[i]+sz,0);
        // Transposed tree minor, eliminate from bottom right.
        for(int y=0;y<83;y++)if(out[y]>=2 && y!=root){
            int j=label[y];
            matrix[j][j]=out[y];
            for(int x:prev[y])if(edge[y][x] && label[x]>=0)matrix[label[x]][j]-=edge[y][x];
        }
        ll last=1;
        for(int k=sz-1;k>=0;k--){
            ll v=matrix[k][k];if(!v)return 0;
            for(int i=0;i<k;i++)for(int j=0;j<k;j++)
                matrix[i][j]=(big(matrix[i][j])*v-big(matrix[i][k])*matrix[k][j])/last;
            last=v;
        }
        assert(last>=0 && last*fac%divisor==0 && last*fac/divisor<(big(1)<<100));
        return last*fac/divisor;
    }
    int bound(const string& path){
        int score=0,delta[83]={};
        for(int i=0;i<path.size();i++){
            int y=path[i];
            score+=y!=row[i];
            delta[y]++;delta[row[i]]--;
        }
        for(int x:delta)score+=max(x,0);
        return score;
    }
    void visit(int maxnodes,int cutoff){
        using Item=pair<big,string>;
        priority_queue<Item> heap;
        big total=count(row[0],n-1),done=0,bin[140]={};
        heap.push({total,string(1,char(row[0]))});
        int splits=0;
        while(!heap.empty() && splits<maxnodes && big(done)*10<big(total)*9){
            auto e=heap.top();heap.pop();splits++;
            big sum=0;
            string& s=e.second;
            for(int i=1;i<s.size();i++)alter(s[i-1],s[i],-1);
            int x=s.back();
            for(int y:dest[x])if(edge[y][x]){
                alter(x,y,-1);
                big w=count(y,n-s.size()-1);
                alter(x,y,1);
                if(!w)continue;
                sum+=w;
                s.push_back(char(y));
                int b=bound(s);
                if(b>=cutoff || s.size()==n){bin[b]+=w;if(b>=cutoff)done+=w;}
                else heap.push({w,s});
                s.pop_back();
            }
            assert(sum==e.first);
            for(int i=1;i<s.size();i++)alter(s[i-1],s[i],1);
        }
        while(!heap.empty()){bin[bound(heap.top().second)]+=heap.top().first;heap.pop();}
        cout<<splits<<" "<<decimal(total);
        for(int i=0;i<n;i++)cout<<" "<<decimal(bin[i]);
        cout<<"\n";
    }
};
int main(){
    int n,m,k;
    while(cin>>n>>m>>k){Reverse g(n);g.visit(m,k);}
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
