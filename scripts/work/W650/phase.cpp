#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <string>
using namespace std;
// Families: full old, full new, base old, base new. Four nested/aligned
// options each, then mixed and unrestricted with local offset.
using V=array<int,36>;
constexpr int INF=2000;
string paths[10][4];
int n,c[135],height_[10];
V edge[136][10];
int mod(int x,int b){return (x%b+b)%b;}
void merge(V& a,const V& b){for(int j=0;j<36;j++)a[j]=min(a[j],b[j]);}
void step(V& v,const V& u,const V& w){for(int j=0;j<36;j++)v[j]=min(v[j],u[j]+w[j]);}
V solve(bool reverse){
    int len[1024]={};
    for(int s=1;s<1024;s++)for(int j=0;j<10;j++)if((s>>j)&1)len[s]+=height_[j];
    V dp[1024];
    dp[0].fill(0);
    for(int s=1;s<1024;s++){
        dp[s].fill(INF);
        for(int j=0;j<10;j++)if((s>>j)&1){
            int b=s^(1<<j);
            step(dp[s],dp[b],edge[reverse?n-len[s]:len[b]][j]);
        }
    }
    return dp[1023];
}
V primary(int t,int j){
    int h=height_[j];
    V best;best.fill(INF);
    for(int f=0;f<4;f++){
        string a=paths[j][f];
        int m=a.size();
        for(int phase=0;phase<m;phase++)for(int dir:{1,-1})for(int sign:{1,-1}){
            int bad[2]={},diff[85]={};
            for(int y=0;y<h;y++){
                int x=mod(c[t+y]-sign*a[mod(phase+dir*y,m)],83);
                bad[0]+=x>=30; bad[1]+=x>=30&&x<68;
                // All contiguous palettes correspond to a free offset.
                int l=mod(x-29,83);
                diff[l]++;diff[x+1]--;
                if(l>x)diff[0]++;
            }
            for(int k=0;k<2;k++){
                int idx=f*8+k;
                if(sign==1&&dir==1){
                    if(phase==0)best[idx]=bad[k];
                    if(phase==m-h)best[idx+2]=bad[k];
                    best[idx+4]=min(best[idx+4],bad[k]);
                }
                best[idx+6]=min(best[idx+6],bad[k]);
                best[32+k]=min(best[32+k],bad[k]);
            }
            int cover=0;
            for(int l=0;l<83;l++){
                cover+=diff[l];
                best[34]=min(best[34],h-cover);
            }
            // Widen each 30-window to 45 by adding the 15 ranks before it.
            int add[84]={};
            for(int y=0;y<h;y++){
                int x=mod(c[t+y]-sign*a[mod(phase+dir*y,m)],83);
                int l=mod(x+1,83),r=mod(x+15,83);
                add[l]++; add[r+1]--;if(l>r)add[0]++;
            }
            cover=0;
            for(int l=0;l<83;l++){
                cover+=diff[l]+add[l];best[35]=min(best[35],h-cover);
            }
        }
    }
    return best;
}
V alternate(int t,int j){
    V best;best.fill(INF);
    int h=height_[j];
    for(int f=0;f<4;f++){
        auto a=paths[j][f];
        int m=a.size();
        for(int rev=0;rev<2;rev++){
            if(rev)reverse(a.begin(),a.end());
            for(int off=0;off<m;off++){
                for(int sign=1;sign>=-1;sign-=2){
                    int v[14],p=0,q=0;
                    for(int i=0;i<h;i++){
                        v[i]=(166+c[t+i]-sign*int(a[i]))%83;
                        p+=v[i]<30; q+=(v[i]+15)%83<45;
                    }
                    auto save=[&](int id){
                        best[id]=min(best[id],h-p);
                        best[id+1]=min(best[id+1],h-q);
                    };
                    if(!rev&&sign==1){
                        if(off==0)save(8*f);
                        if(off+h==m)save(8*f+2);
                        save(8*f+4);
                    }
                    save(8*f+6);save(32);
                    // An optimal circular window can start at an occupied rank.
                    for(int y=0;y<h;y++){
                        int u=0,w=0;
                        for(int x=0;x<h;x++){
                            int d=(v[x]+83-v[y])%83;
                            u+=d<30; w+=d<45;
                        }
                        best[34]=min(best[34],h-u);
                        best[35]=min(best[35],h-w);
                    }
                }
                rotate(a.begin(),a.begin()+1,a.end());
            }
        }
    }
    return best;
}
int main(){
    for(auto& row:paths)for(auto& path:row)cin>>path;
    while(cin>>n){
        for(int i=0;i<n;i++)cin>>c[i];
        for(int j=0;j<10;j++)height_[j]=(n+9-j)/10;
        bool seen[136][10]={};
        for(int s=0;s<1024;s++){
            int t=0;
            for(int j=0;j<10;j++)if(s&(1<<j))t+=height_[j];
            for(int j=0;j<10;j++)if(!(s&(1<<j))&&!seen[t][j]){
                seen[t][j]=true;
                auto a=primary(t,j),b=alternate(t,j);
                assert(a==b);
                edge[t][j]=a;
            }
        }
        // Unrestricted reuse ignores the original height of the chosen name.
        // If a height is shorter/longer, re-evaluate all names at this height.
        for(int t=0;t<n;t++)for(int j:{0,9})if(seen[t][j]){
            int h=height_[j];
            V all; all.fill(INF);
            for(int x=0;x<10;x++){
                int old=height_[x];
                height_[x]=h;
                auto a=primary(t,x);
                assert(a==alternate(t,x));
                merge(all,a);height_[x]=old;
            }
            for(int x=0;x<10;x++)if(seen[t][x]&&height_[x]==h){
                edge[t][x][34]=all[34];edge[t][x][35]=all[35];
            }
        }
        auto x=solve(false);
        assert(x==solve(true));
        for(auto v:x){assert(v<=n);cout<<v<<" ";}
        cout<<endl;
    }
}
