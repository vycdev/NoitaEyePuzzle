#include <algorithm>
#include <cassert>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
struct Search {
    int a,n,m,w[136],path[136],best[136],dist=0,calls=0;
    int edges[83][83]={};
    vector<int> out[83];
    void dfs(int t,int k,int d) {
        ++calls;
        if(t==m) {
            assert(path[m-1]==w[m-1]);
            if(d>dist) {copy(path,path+m,best);dist=d;}
            return;
        }
        int x=path[t-1];
        for(int equal=0;equal<=1;++equal)
            for(int y:out[x]) {
                if(dist>=50 || calls>=2000000)return;
                if((y==w[t])!=equal || !edges[x][y])continue;
                int z=(y-(y>x)+82*30-17*t)%82;
                if(z>=k && (z<k+a||z>=n+a))continue;
                --edges[x][y];
                path[t]=y;
                dfs(t+1,k+(z>=k),d+1-equal);
                ++edges[x][y];
            }
    }
    void run(){
        int k=0;
        for(int i=0;i<m;++i){
            cin>>w[i];
            best[i]=path[i]=w[i];
            if(!i)continue;
            int x=w[i-1],y=w[i];
            if(i<25) {
                int z=(y-(y>x)+82*30-17*i)%82;
                k+=z>=k;
            }else if(!edges[x][y]++)out[x].push_back(y);
        }
        for(auto& row:out)sort(row.rbegin(),row.rend());
        dfs(25,k,0);
        cout<<calls<<" "<<dist;
        for(int i=0;i<m;++i)cout<<" "<<best[i];
        cout<<endl;
    }
};
int main(){
    while(true){
        Search s;
        if(!(cin>>s.a>>s.n>>s.m))break;
        s.run();
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<endl;
}
