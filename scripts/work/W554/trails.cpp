// Distinct Euler words from an edge inventory. Same target as W533 stream
// with both ends constrained, only unclocked alphabet membership to track.
#include <algorithm>
#include <cassert>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
using List=vector<int>;
constexpr int M=140;
int n,start,policy,qty[83][83],rankof[83][83],orig[M];
int hist[2][M],maxd[2]={-1,-1};
List path,best[2],adj[2][83],available[2][M][83];
long long visited;
double cap;
clock_t began;
int letter(int a,int b,int t){
    return (rankof[a][b]+82*40-17*t)%82;
}
bool connected(int x,int left){
    // Visit residual edges in forward (or reverse) order from current endpoint.
    int q[83]={x},end=1;
    bool seen[83]={};
    seen[x]=true;
    for(int i=0;i<end;i++){
        int a=q[i];
        for(int b:adj[policy][a]){
            int k=policy?qty[b][a]:qty[a][b];
            if(!k) continue;
            left-=k;
            if(!seen[b]) seen[b]=true,q[end++]=b;
        }
    }
    return left==0;
}
void dfs(int l,int r,int d,int high){
    if(++visited>600000000||(visited%65536==0 && double(clock()-began)/CLOCKS_PER_SEC>=cap)) throw 1;
    int a=path[l],z=path[r];
    if(l+1==r){
        if(!qty[a][z]) return;
        high=max(high,letter(a,z,r));
        for(int i=0;i<2;i++) if(high<(i?29:26)){
            hist[i][d]++;
            if(d>maxd[i]||(d==maxd[i]&&path>best[i])){
                maxd[i]=d;best[i]=path;
            }
        }
        return;
    }
    auto& left=available[0][l+1][a];
    auto& right=available[1][r][z];
    int nl=0,nr=0;
    for(int x:left) nl+=qty[a][x]>0;
    if(!nl) return;
    for(int x:right) nr+=qty[x][z]>0;
    if(!nr) return;
    if((r-l)%(policy?9:12)==0 && !connected(policy?z:a,r-l)) return;
    if(nl<nr||(nl==nr&&!policy)){
        for(int x:left) if(qty[a][x]){
            --qty[a][x];path[l+1]=x;
            dfs(l+1,r,d+(x!=orig[l+1]),max(high,letter(a,x,l+1)));
            ++qty[a][x];
        }
    }else{
        for(int x:right) if(qty[x][z]){
            --qty[x][z];path[r-1]=x;
            dfs(l,r-1,d+(x!=orig[r-1]),max(high,letter(x,z,r)));
            ++qty[x][z];
        }
    }
}
int main(){
    began=clock();
    cin>>policy>>n>>start>>cap;
    assert(n<M&&start>=0&&start<n-1);
    for(int a=0;a<83;a++){
        int index=0;
        for(int b=0;b<83;b++) if(b!=a) rankof[a][b]=policy?index++:b-(b>a);
    }
    path.resize(n);
    int high=0;
    for(int i=0;i<n;i++){
        cin>>orig[i];path[i]=orig[i];
        if(!i) continue;
        int a=orig[i-1],b=orig[i];
        assert(a!=b);
        if(i<=start) high=max(high,letter(a,b,i));
        else if(!qty[a][b]++) adj[0][a].push_back(b),adj[1][b].push_back(a);
    }
    for(int t=start+1;t<n;t++) for(int a=0;a<83;a++)
        for(int b:adj[0][a]) if(letter(a,b,t)<29){
            available[0][t][a].push_back(b);
            available[1][t][b].push_back(a);
        }
    try{if(high<29) dfs(start,n-1,0,high);}
    catch(int){cout<<"cap ";}
    cout<<visited<<" "<<double(clock()-began)/CLOCKS_PER_SEC<<"\n";
    for(int i=0;i<2;i++){
        for(int j=0;j<n;j++) cout<<hist[i][j]<<" ";
        for(int x:best[i]) cout<<x<<" ";
        cout<<"\n";
    }
}
