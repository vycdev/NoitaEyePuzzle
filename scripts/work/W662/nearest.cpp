// Forward min-plus transitions and explicit traceback. The last symbol
// for second internal rank v has only two possible values at a given tick.
#include <algorithm>
#include <cassert>
#include <ctime>
#include <cstring>
#include <iostream>
#include <vector>
using namespace std;
using B=unsigned char;
constexpr int N=82;
constexpr B INF=180;
struct Layer{B val[N][2][N];};
Layer layers[69], ranges;
int mod(int x){return (x+82*16)%82;}
int step(int t,int z,int p){
    int i=(z+17*t)%82;
    return i+(i>=p);
}
int pred(int t,int v,int k){return t==1?66:(v+17*(t-1))%82+k;}
int solve(int a,int b,int size,const vector<int>& row,vector<int>& text){
    int n=row.size(),pairs=(n-1)/2;
    memset(&layers[0],INF,sizeof(Layer));
    layers[0].val[0][0][0]=0;
    for(int j=0;j<pairs;j++){
        int t=2*j+1;
        Layer &before=layers[j], &after=layers[j+1];
        memset(&after,INF,sizeof(after));
        // At fixed v and k minimize over u=X-x, 0<=x<size.
        for(int v=0;v<N;v++) for(int k=0;k<2;k++){
            B buf[164];
            memcpy(buf,before.val[v][k],N);
            memcpy(buf+N,buf,N);
            B* out=ranges.val[v][k];
            memcpy(out,buf,N);
            for(int x=1;x<size;x++) for(int X=0;X<N;X++)
                out[X]=min(out[X],buf[N+X-x]);
        }
        for(int Y=0;Y<N;Y++){
            B low[N],high[N],idx[N];
            memset(low,INF,N); memset(high,INF,N);
            for(int X=0;X<N;X++) idx[X]=(X+a*Y+17*t)%N;
            // Partition v=Y-y by which side of deletion it falls on.
            for(int y=0;y<size;y++){
                int v=mod(Y-y);
                for(int k=0;k<2;k++){
                    B last=pred(t,v,k);
                    B* cost=ranges.val[v][k];
                    for(int X=0;X<N;X++){
                        low[X]=min(low[X],idx[X]>=last?cost[X]:INF);
                        high[X]=min(high[X],idx[X]<last?cost[X]:INF);
                    }
                }
            }
            for(int X=0;X<N;X++){
                int r=(X+a*Y)%N,s=(Y+b*r)%N,h=(s+17*(t+1))%N;
                for(int inc=0;inc<2;inc++){
                    int l=idx[X]+inc,k=(h>=l);
                    B z=(inc?low[X]:high[X])+(l!=row[t])+(h+k!=row[t+1]);
                    after.val[s][k][r]=min(after.val[s][k][r],z);
                }
            }
        }
    }
    int best=INF,r=-1,s=-1,k=-1,tail=0,t=2*pairs+1;
    for(int v=0;v<N;v++)for(int l=0;l<2;l++)for(int u=0;u<N;u++){
        int cost=layers[pairs].val[v][l][u];
        if(cost>=best) continue;
        int x=0;
        if(t<n){
            int p=pred(t,v,l);
            x=mod(row[t]-(row[t]>p)-17*t-u-a*v+82*40);
            if(x>=size || row[t]==p){x=0; ++cost;}
        }
        if(cost<best){best=cost;r=u;s=v;k=l;tail=x;}
    }
    assert(best<=n-1);
    text.assign(n,0);
    if(t<n) text[t]=tail;
    for(int j=pairs;j>0;j--){
        int tick=2*j-1,goal=layers[j].val[s][k][r];
        int Y=mod(s-b*r),X=mod(r-a*Y);
        bool found=false;
        for(int x=0;x<size && !found;x++)for(int y=0;y<size && !found;y++)
        for(int l=0;l<2;l++){
            int u=mod(X-x),v=mod(Y-y);
            int i=step(tick,r,pred(tick,v,l)),z=step(tick+1,s,i);
            if(z!=(s+17*(tick+1))%82+k) continue;
            if(layers[j-1].val[v][l][u]+(i!=row[tick])+(z!=row[tick+1])!=goal) continue;
            text[tick]=x;text[tick+1]=y;
            r=u;s=v;k=l;found=true;break;
        }
        assert(found);
    }
    assert(r==0 && s==0 && k==0);
    return best;
}
int main(){
    int a,b,size,n,num=0;
    while(cin>>a>>b>>size>>n){
        vector<int> row(n),text;
        for(auto& x:row) cin>>x;
        int value=solve(a,b,size,row,text);
        cout<<value;
        for(auto x:text) cout<<' '<<x;
        cout<<'\n';
        if(++num%256==0) cerr<<num<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
        if(clock()>1200.0*CLOCKS_PER_SEC) return 2;
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<endl;
}
