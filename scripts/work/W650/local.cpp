#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <string>
using namespace std;
using Table=array<array<int,10>,136>;
int n,c[135],h[10],len[1024],ord[2][10];
string path_[4][10];
bool admissible(int t,int y,int j,int f,int phase,int dir,int sign,int wide){
    const auto& p=path_[f][j];int m=p.size();
    int z=(c[t+y]+166-sign*p[(phase+dir*y+m)%m])%83;
    return z<30||(wide&&z>=68);
}
int cap(int t,int j,int f,int phase,int dir,int sign,int wide){
    int cur=0,best=0;
    for(int y=0;y<2*h[j];y++){
        if(admissible(t,y%h[j],j,f,phase,dir,sign,wide))cur++;
        else cur=0;
        best=max(cur,best);
    }
    return min(h[j],best);
}
int alt(int t,int j,int f,int phase,int dir,int sign,int wide){
    auto p=path_[f][j];
    int m=p.size();
    int bits=0;
    for(int y=0;y<h[j];y++){
        int idx=((phase+dir*y)%m+m)%m;
        int shift=(sign*int(p.at(idx))+166-(wide?15:0))%83;
        if((83+c[t+y]-shift)%83<(wide?45:30))bits|=1<<y;
    }
    int z=bits|(bits<<h[j]),ans=0;
    while(z){z&=z<<1;ans++;}
    return min(h[j],ans);
}
int fixed(const Table& a,int o){
    int best=0;
    for(int r=0;r<10;r++){
        int pos=0,limit=n-r;
        for(int j:ord[o]){
            limit=min(limit,10*a[pos][j]+(10+j-r)%10);
            pos+=h[j];
        }
        best=max(best,limit);
    }
    return best;
}
int optimize(const Table& a){
    int best=0;
    for(int r=0;r<10;r++){
        int dp[1024]={};
        dp[0]=n-r;
        for(int s=0;s<1023;s++)if(dp[s]>best){
            for(int free=1023^s;free;free&=free-1){
                int j=__builtin_ctz(free);
                int& z=dp[s|(1<<j)];
                z=max(z,min(dp[s],10*a[len[s]][j]+(10+j-r)%10));
            }
        }
        best=max(best,dp[1023]);
    }
    return best;
}
// Independently propagate the set of starts allowed by the actual
// cell counts in a proposed interval, traversing from the trailing end.
int starts[136][10][15];
bool possible(const Table& a,int length,int order){
    if(length>n)return false;
    int dp[1024]={};
    dp[0]=1023;
    for(int s=0;s<1023;s++)if(dp[s]){
        int end=n-len[s];
        for(int free=1023^s;free;free&=free-1){
            int j=__builtin_ctz(free);
            if(order<2&&ord[order][9-__builtin_popcount(s)]!=j)continue;
            int k=a[end-h[j]][j];
            dp[s|(1<<j)]|=dp[s]&starts[length][j][k];
        }
    }
    return dp[1023]!=0;
}
int main(){
    for(auto& family:path_)for(auto& path:family)cin>>path;
    for(int j=0;j<10;j++){ord[0][j]=j;cin>>ord[1][j];}
    while(cin>>n){
        for(int i=0;i<n;i++)cin>>c[i];
        for(int j=0;j<10;j++)h[j]=(n+9-j)/10;
        bool seen[136][10]={};
        for(int s=0;s<1024;s++){
            len[s]=0;
            for(int j=0;j<10;j++)if(s&(1<<j))len[s]+=h[j];
            for(int j=0;j<10;j++)if(!(s&(1<<j)))seen[len[s]][j]=true;
        }
        for(int l=0;l<=n;l++){
            for(int j=0;j<10;j++)fill_n(starts[l][j],15,0);
            for(int r=0;r<10&&r+l<=n;r++){
                int load[10]={};
                for(int pos=r;pos<r+l;pos++)load[pos%10]++;
                for(int j=0;j<10;j++)
                    for(int k=load[j];k<=14;k++)starts[l][j][k]|=1<<r;
            }
        }
        for(int wide:{0,1})for(int f:{-1,0,1,2,3}){
            int best[3]={},g=max(f,0);
            int m=path_[g][0].size(),w=path_[g][9].size();
            int period=lcm(m,w);
            for(int sign:{1,-1})for(int dir:{1,-1}){
                if(f<0&&(sign<0||dir<0))continue;
                // Combine all compatible wall phases. There is only
                // one wall, so only one of these capacities is used.
                int walls[136][4]={};
                for(int t=0;t<n;t++)if(seen[t][9]){
                    for(int k=0;k<(f<0?1:w);k++){
                        int& v=walls[t][k%gcd(m,w)];
                        v=max(v,cap(t,9,g,k,dir,sign,wide));
                    }
                }
                for(int p=0;p<(f<0?1:m);p++){
                    Table a={};
                    for(int t=0;t<n;t++)for(int j=0;j<10;j++)if(seen[t][j]){
                        a[t][j]=j==9?walls[t][p%gcd(m,w)]:cap(t,j,g,p,dir,sign,wide);
                        int other=0;
                        for(int k=p;k<(f<0?1:period);k+=m){
                            other=max(other,alt(t,j,g,k,dir,sign,wide));
                            if(j<9)break;
                        }
                        assert(a[t][j]==other);
                    }
                    int b[]={fixed(a,0),fixed(a,1),optimize(a)};
                    for(int o=0;o<3;o++){
                        assert(possible(a,b[o],o)&&!possible(a,b[o]+1,o));
                        best[o]=max(best[o],b[o]);
                    }
                }
            }
            for(int k:best)cout<<k<<" ";
        }
        cout<<endl;
    }
}
