// Max distance and number of distinct admissible Euler trails per panel.
#include <iostream>
#include <cassert>
#include <vector>
#include <algorithm>
#include <ctime>
using namespace std;
int back[64][82][82],chart[83][83],prefix;
int cls(int v){return v%41==0?v+2:v%2;}
struct Search {
    vector<int> w,goal;
    int counts[83][83]={},used[136]={};
    vector<int> dest[83],edge[83];
    int nodes=0,best=-1,ways=0,key;
    bool alternate;
    Search(vector<int> row,int start,int k,bool alt):w(row),key(k),alternate(alt){
        goal.resize(w.size());
        for(int i=1;i<w.size();i++){
            int u=w[i-1],v=w[i];
            goal[i]=cls((v-(v>u)+82*40-17*i)%82);
            if(i<=start)continue;
            if(!counts[u][v]++)dest[u].push_back(v);
            edge[u].push_back(i);
        }
    }
    void dfs(int t,int u,int p,int dist){
        if(++nodes>2000000)return;
        if(t==w.size()){
            assert(u==w.back());best=max(best,dist);ways++;return;
        }
        if(!alternate){
            for(int v:dest[u])if(counts[u][v]){
                int z=(v-(v>u)+3280-17*t)%82;
                int x=key<0?0:back[key][p][z];
                if(key<0?cls(z)!=goal[t]:x>=29)continue;
                counts[u][v]--;
                dfs(t+1,v,x,dist+(v!=w[t]));
                counts[u][v]++;
            }
        }else{
            bool seen[83]={};
            for(int i:edge[u])if(!used[i]){
                int v=w[i];
                if(seen[v])continue;
                seen[v]=true;
                int z=(chart[u][v]+82-(t*17%82))%82;
                int x=0;
                if(key<0){
                    int q=(chart[w[t-1]][w[t]]+82-(t*17%82))%82;
                    if((z%41==0)!=(q%41==0) || z%2!=q%2)continue;
                }else{
                    int h=((key/8+1)*p+key%8)%40;
                    int m=2*h+1+(h>19?2:0);
                    while(x<29 && m*x%82!=z)x++;
                    if(x>=29)continue;
                }
                used[i]=1;
                dfs(t+1,v,x,dist+(w[t]!=v));
                used[i]=0;
            }
        }
    }
};
int main(){
    for(int u=0;u<83;u++){
        int i=0;
        for(int v=0;v<83;v++)if(v!=u)chart[u][v]=i++;
    }
    for(int k=0;k<64;k++)for(int p=0;p<82;p++){
        int i=((k/8+1)*p+k%8)%40;
        for(int x=0;x<82;x++)back[k][p][(2*i+1+2*(i>=20))*x%82]=x;
    }
    int start,k,p,n;
    while(cin>>start>>k>>p>>n){
        vector<int> row(n);for(int&v:row)cin>>v;
        Search a(row,start,k,false),b(row,start,k,true);
        a.dfs(start+1,row[start],p,0);
        b.dfs(start+1,row[start],p,0);
        assert(a.nodes==b.nodes);
        if(a.nodes<=2000000)assert(a.best==b.best && a.ways==b.ways);
        cout<<a.nodes<<" "<<a.best<<" "<<a.ways<<"\n";
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
