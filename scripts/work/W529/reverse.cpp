#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;

static bool gram[31][31][31];
static int norm[83],row[100],word[22];
struct Block {
    int a,b,y,z,within,upper;
};
static Block blocks[9][100];
static unsigned char edge[9][100][100];
static long long calls;

// Join at the LEFT of the chosen suffix. No orbit can be used twice.
bool feasible(int t,int after,unsigned used,int need){
    ++calls;
    if(t<0)return need<=0;
    for(int j=0;j<100;j++){
        unsigned bit=1u<<(j%20);
        if(bit&used)continue;
        Block v=blocks[t][j];
        int cross=after<0 ? 0 : edge[t+1][after][j];
        if(v.upper+cross<need)continue;
        if(feasible(t-1,j,used|bit,need-cross-v.within))return true;
    }
    return false;
}

int bound(int d,int sign,int direction,int phase,int offset,int &last){
    int start=0,high=0;
    last=-1;
    // At a clipped left edge j indexes the first INCLUDED cell.
    while(start<40){
        int len=min(40-start,5-(start==0?offset:0));
        int t=++last;
        high=0;
        for(int j=0;j<100;j++){
            int v[5],hits=0;
            for(int i=0;i<len;i++){
                int k=word[(phase+(start+i)*(22+direction))%22];
                v[i]=norm[(row[(j+100+i*d)%100]+83-sign*k)%83];
                if(i>=2)hits+=gram[v[i-2]][v[i-1]][v[i]];
            }
            int a=v[0],b=len>1?v[1]:30,y=len>1?v[len-2]:30,z=v[len-1];
            int best=0;
            if(t){
                for(int prev=0;prev<100;prev++){
                    const Block &p=blocks[t-1][prev];
                    int extra=gram[p.y][p.z][a]+gram[p.z][a][b];
                    edge[t][j][prev]=extra;
                    best=max(best,p.upper+extra);
                }
            }
            blocks[t][j]={a,b,y,z,hits,hits+best};
            high=max(high,hits+best);
        }
        start+=len;
    }
    return high;
}
int main(){
    int n;
    cin>>n;
    for(int i=0;i<n;i++){
        int x,y,z;
        cin>>x>>y>>z;
        gram[x][y][z]=1;
    }
    for(auto &x:norm)cin>>x;
    for(auto &x:word)cin>>x;
    while(cin>>row[0]){
        for(int j=1;j<100;j++)cin>>row[j];
        int possible=0,hist[39]={};
        calls=0;
#ifdef ORBIT
        int pinned=0,eligible=0;
#endif
        for(int d:{-20,20})for(int sign:{-1,1})for(int direction:{-1,1})
        for(int phase=0;phase<22;phase++)for(int offset=0;offset<5;offset++){
            int t;
            int upper=bound(d,sign,direction,phase,offset,t);
            assert(0<=upper&&upper<=38);
            hist[upper]++;
            bool ok=upper>=31 && feasible(t,-1,0,31);
            possible+=ok;
#ifdef ORBIT
            if(sign==1 && direction==1){
                for(int start=offset;start<=60;start+=5){
                    if(start%22!=phase)continue;
                    eligible++;
                    pinned+=ok;
                }
            }
#endif
        }
#ifdef ORBIT
        assert(eligible==122);
        cout<<pinned<<" ";
#endif
        cout<<possible<<" "<<calls;
        for(int x:hist)cout<<" "<<x;
        cout<<endl;
    }
}
