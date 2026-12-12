// Count Euler words (parallel edge instances indistinguishable), one body per run.
#include <algorithm>
#include <cassert>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
constexpr int M=140;
using Word=vector<int>;
int n,start,rev,qty[83][83],original[M],unclocked[M],hist[33][M],maximums[33];
Word path, best[33], adj[83], exits[M][83];
long long nodes;
clock_t began;
double cap;
int rankAt(int a,int b,int t){
    int r=b-(b>a);
    if(rev){ // independent list position
        r=0;
        for(int i=0;i<b;i++) if(i!=a) ++r;
    }
    return (r+82*30-17*t)%82;
}
void record(int dist){
    bool en=true;
    vector<int> high;
    for(int t=1;t<n;t++){
        int r=unclocked[t];
        if(r>=30)return;
        if(r>=26)en=false;
        if(r>=28)high.push_back(t-1);
    }
    for(int k=0;k<33;k++){
        if(k==31 && !en)continue;
        if(k<31){
            bool ok=true;
            for(int i:high) if(unclocked[1+(i+k-15+15*(n-1))%(n-1)]&1){ok=false;break;}
            if(!ok)continue;
        }
        ++hist[k][dist];
        if(dist>maximums[k] || (dist==maximums[k] && path>best[k])){
            maximums[k]=dist;
            best[k]=path;
        }
    }
}
bool feasible(int src,int need){
    bool seen[83]={}; int todo[83]={src},end=1;
    seen[src]=true;
    for(int i=0;i<end;i++){
        int a=todo[i];
        for(int b:adj[a]) if(qty[a][b]){
            need-=qty[a][b];
            if(!seen[b]){seen[b]=true;todo[end++]=b;}
        }
    }
    return need==0;
}
void dfs(int position,int dist){
    if(++nodes>500000000 || (nodes%65536==0 && double(clock()-began)/CLOCKS_PER_SEC>=cap))throw 1;
    int a=path[position];
    int left=rev?position-start:n-1-position;
    if(!left){record(dist);return;}
    if(left%10==0 && !feasible(a,left))return;
    int j=position+(rev?-1:1),t=max(j,position);
    for(int b:exits[t][a])if(qty[a][b]){
        --qty[a][b];
        path[j]=b;
        unclocked[t]=rankAt(path[t-1],path[t],t);
        dfs(j,dist+(original[j]!=b));
        ++qty[a][b];
    }
}
int main(){
    began=clock();
    cin>>rev>>n>>start>>cap;
    assert(1<n && n<M && start>=0 && start<n);
    path.resize(n);
    for(int i=0;i<n;i++){
        cin>>original[i]; path[i]=original[i];
        if(i>0)unclocked[i]=rankAt(path[i-1],path[i],i);
        if(i>start){
            int a=path[i-1],b=path[i];
            if(rev)swap(a,b);
            if(!qty[a][b]++)adj[a].push_back(b);
        }
    }
    for(int t=start+1;t<n;t++)for(int a=0;a<83;a++)for(int b:adj[a])
        if((rev?rankAt(b,a,t):rankAt(a,b,t))<30)exits[t][a].push_back(b);
    try{dfs(rev?n-1:start,0);}
    catch(int){cout<<"cap ";}
    cout<<nodes<<" "<<double(clock()-began)/CLOCKS_PER_SEC<<"\n";
    for(int k=0;k<33;k++){
        for(int i=0;i<n;i++)cout<<hist[k][i]<<" ";
        for(int x:best[k])cout<<x<<" ";
        cout<<"\n";
    }
}
