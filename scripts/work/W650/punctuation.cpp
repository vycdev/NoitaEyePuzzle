#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <set>
using namespace std;
using M=unsigned __int128;
using V=array<int,6>;
using State=array<M,14>;
int n[9],c[9][135],h[9][10],base[9][1024],order_[10],pos[9];
int seq[2][9]={{3,1,7,5,8,2,6,0,4},{3,1,8,5,7,0,2,6,4}};
M origins[6][83];
vector<int> palette[6],options[9];
bool ok[6][83];
V edges[1024][10];
int attempts;
V compute(int s,int j){
    V cost={};
    for(int d=0;d<14;d++){
        int obs[9],m=0;
        for(int i=0;i<9;i++)if(h[i][j]>d)
            obs[m++]=c[i][base[i][s]+d];
        if(!m)continue;
        for(int k=0;k<6;k++){
            M reach[10]={};
            reach[0]=(M(1)<<83)-1;
            int votes[83]={};
            for(int i=0;i<m;i++){
                for(int l=i+1;l>0;l--)reach[l]|=reach[l-1]&origins[k][obs[i]];
                for(int v:palette[k])votes[(83+obs[i]-v)%83]++;
            }
            int q=m;
            while(!reach[q])q--;
            assert(q==*max_element(votes,votes+83));
            cost[k]+=m-q;
        }
    }
    return cost;
}
void take(V& a,V b){for(int k=0;k<6;k++)a[k]=min(a[k],b[k]);}
V add(V a,const V& b){for(int k=0;k<6;k++)a[k]+=b[k];return a;}
V eval(const int* o){
    V cost={};int b=0;
    for(int j=0;j<10;j++){cost=add(cost,edges[b][o[j]]);b|=1<<o[j];}
    return cost;
}
bool replay(int a,int j){
    for(int d=0;d<14;d++){
        int x=-1;
        for(int z=0;z<=a;z++){
            int i=seq[1][z];
            if(h[i][j]>d){x=c[i][pos[i]+d];break;}
        }
        if(x<0)continue;
        bool good=false;
        for(int p:palette[0]){
            bool fits=true;
            for(int z=0;z<=a;z++){
                int i=seq[1][z];
                if(h[i][j]>d&&!ok[0][(83+c[i][pos[i]+d]-x+p)%83]){fits=false;break;}
            }
            if(fits){good=true;break;}
        }
        if(!good)return false;
    }
    return true;
}
int walk(int a,int j,State masks,bool alt){
    if(a==9)return 1;
    int i=seq[alt][a];
    for(int t:options[i]){
        if(attempts==10000000)return -1;
        attempts++;
        State next=masks;
        pos[i]=t;
        if(!alt){
            bool feasible=true;
            for(int d=0;d<h[i][j];d++){
                next[d]&=origins[0][c[i][t+d]];
                if(!next[d]){feasible=false;break;}
            }
            if(!feasible)continue;
        }else if(!replay(a,j))continue;
        int r=walk(a+1,j,next,alt);
        if(r)return r;
    }
    return 0;
}
#ifndef PUNCT_COVER
int main(){
    for(int k=0;k<6;k++){
        int m;cin>>m;
        while(m--){
            int p;cin>>p;palette[k].push_back(p);ok[k][p]=true;
            for(int x=0;x<83;x++)origins[k][x]|=M(1)<<((x+83-p)%83);
        }
    }
    for(auto& j:order_)cin>>j;
    for(int plant=0;plant<2;plant++){
        for(int i=0;i<9;i++){
            cin>>n[i];for(int t=0;t<n[i];t++)cin>>c[i][t];
            for(int j=0;j<10;j++)h[i][j]=(n[i]+9-j)/10;
            for(int s=0;s<1024;s++){
                base[i][s]=0;for(int j=0;j<10;j++)if(s>>j&1)base[i][s]+=h[i][j];
            }
        }
        V dp[1024];dp[0]={};
        for(int s=1;s<1024;s++){
            dp[s].fill(2000);
            for(int j=0;j<10;j++)if(s>>j&1){
                int b=s^(1<<j);edges[b][j]=compute(b,j);
                take(dp[s],add(dp[b],edges[b][j]));
            }
        }
        int o[10]={0,1,2,3,4,5,6,7,8,9};
        V best;best.fill(2000);
        V sorted=eval(o);int count=0;
        do{
            int where[10];for(int i=0;i<10;i++)where[o[i]]=i;
            if(where[2]>where[3]||where[3]>where[4]||where[8]>where[9])continue;
            take(best,eval(o));count++;
        }while(next_permutation(o,o+10));
        assert(best==dp[1023]&&count==302400);
        for(auto v:{sorted,eval(order_),best})for(int y:v)cout<<y<<" ";
        cout<<endl;
        if(plant)assert(best[0]==0);
        State all;all.fill((M(1)<<83)-1);
        for(int start=90;start>=0;start-=10){
            bool pass=false,cap=false;
            for(int j:{0,1,2,5,6,7,8}){
                int result[2];
                cout<<start<<" "<<j;
                for(int alt=0;alt<2;alt++){
                    for(int i=0;i<9;i++){
                        set<int> offsets;
                        if(i==3)offsets.insert(start);
                        else if(!alt){
                            for(int s=0;s<1024;s++)if(!(s>>j&1))offsets.insert(base[i][s]);
                        }else{
                            int r=n[i]%10-(j<n[i]%10);
                            for(int a=0;a<=r;a++)for(int b=0;b<=9-r;b++)
                                offsets.insert(n[i]-h[i][j]-a*(n[i]/10+1)-b*(n[i]/10));
                        }
                        options[i].assign(offsets.begin(),offsets.end());
                    }
                    attempts=0;result[alt]=walk(0,j,all,alt);
                    cout<<" "<<result[alt]<<" "<<attempts;
                }
                cout<<endl;
                if(result[0]<0||result[1]<0)cap=true;
                else assert(result[0]==result[1]);
                if(result[0]==1&&result[1]==1){pass=true;break;}
            }
            if(plant)assert(pass);
            if(!pass&&!cap)break;
        }
    }
}
#endif
