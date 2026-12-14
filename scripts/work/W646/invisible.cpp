// Maximal alternative with ≤2 displayed edits and no changed residue.
#include <iostream>
#include <algorithm>
#include <cassert>
#include <ctime>
using namespace std;
struct Max {
    int score=-1,i=0,u=0,j=0,v=0;
    void see(int s,int f,int x,int g,int y){
        if(s>score)*this={s,f,x,g,y};
    }
    void dump()const{cout<<score<<" "<<i<<" "<<u<<" "<<j<<" "<<v<<" ";}
};
int x[136],w[136],tap[136],delta[136],freq[83],pool[83][82],rankof[83][83],n,a,b;
long long visits=0;
Max singles[83],both;
bool legal(int i,int v){
    return v!=w[i-1]&&(i+1==n||v!=w[i+1]);
}
void dfs(int t,int prev,int score,int i,int u,int j,int v){
    for(;t<n;t++){
        ++visits;
        int ref=tap[t];
        int offset=a+17*t+b*(x[ref]+13*delta[ref]);
        if(!j){
            for(int y=x[t]%13;y<29;y+=13){
                int alt=pool[prev][(y+offset)%82];
                if(alt==w[t])continue;
                delta[t]=(y-x[t])/13;
                if(!i)dfs(t+1,alt,score+(x[t]!=y),t,alt,0,0);
                else if((freq[w[i]]>=3||w[i]!=w[t])&&(legal(i,u)||legal(t,alt)))
                    dfs(t+1,alt,score+(x[t]!=y),i,u,t,alt);
            }
        }
        if(prev==w[t])return;
        int k=-b*delta[ref];
        int y=x[t]+13*k;
        int z=(rankof[prev][w[t]]+3280-offset)%82;
        // A predecessor-only rank-index perturbation is incompatible with
        // a preserved residue. The next equality is decisive in both directions.
        bool keep=rankof[prev][w[t]]==rankof[w[t-1]][w[t]]&&y>=0&&y<29;
        assert(keep==(z<29&&z%13==x[t]%13));
        if(!keep)return;
        assert(z==y);
        delta[t]=k;
        score+=k!=0;
        prev=w[t];
    }
    if(j)both.see(score,i,u,j,v);
    else if(i)singles[w[i]].see(score,i,u,0,0);
}
int main(){
    for(int u=0;u<83;u++)for(int v=0,r=0;v<83;v++)if(v!=u){
        rankof[u][v]=r;pool[u][r++]=v;
    }
    while(cin>>a>>b>>n){
        for(int&f:freq)cin>>f;
        for(int t=0;t<n;t++)cin>>w[t];
        for(int t=1;t<n;t++){
            cin>>x[t];
            tap[t]=max(0,t-1-(x[t-1]+a)%13);
        }
        fill(singles,singles+83,Max{});
        both=Max{};
        dfs(1,66,0,0,0,0,0);
        both.dump();
        for(auto &s:singles)if(s.score>=0)s.dump();
        cout<<"\n";
    }
    cout<<visits<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
