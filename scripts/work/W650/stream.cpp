#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;
using C=array<int,3>;
int n[9],c[9][135],h[9][10],base[9][1024],id[10];
C edge[1024][10];
C add(C a,C b){return {a[0]+b[0],a[1]+b[1],max(a[2],b[2])};}
void take(C& a,C b){for(int k=0;k<3;k++)a[k]=min(a[k],b[k]);}
C step(int mask,int s,int j){
    C result={};
    for(int d=0;d<14;d++){
        int v[9],m=0;
        for(int i=0;i<9;i++)if((mask>>i&1)&&d<h[i][j])
            v[m++]=c[i][base[i][s]+d];
        if(!m)continue;
        C x={m,m,83};
        // Every optimal interval can slide to an occupied point.
        for(int a=0;a<m;a++){
            int p=0,q=0,w=1;
            for(int b=0;b<m;b++){
                int dist=(83+v[b]-v[a])%83;
                p+=dist>=30;q+=dist>=45;w=max(w,dist+1);
            }
            take(x,{p,q,w});
        }
        // Independent occupancy by sweeping each possible offset.
        int freq[83]={};for(int a=0;a<m;a++)freq[v[a]]++;
        C y={m,m,83};
        int p=0,q=0,gap=0;
        for(int t=0;t<45;t++){if(t<30)p+=freq[t];q+=freq[t];}
        for(int t=0;t<166;t++){
            if(!freq[t%83])gap++;else gap=0;
            take(y,{m-p,m-q,83-gap});
            p+=freq[(t+30)%83]-freq[t%83];q+=freq[(t+45)%83]-freq[t%83];
        }
        assert(x==y); result=add(result,x);
    }
    return result;
}
int main(){
    for(int& i:id)cin>>i;
    for(int p=0;p<3;p++){
        for(int i=0;i<9;i++){
            cin>>n[i];for(int t=0;t<n[i];t++)cin>>c[i][t];
            for(int j=0;j<10;j++)h[i][j]=(n[i]+9-j)/10;
            for(int s=0;s<1024;s++){
                base[i][s]=0;
                for(int j=0;j<10;j++)if(s&(1<<j))base[i][s]+=h[i][j];
            }
        }
        for(int m=1;m<=511;m++)if(m==511||(!p&&__builtin_popcount(m)==3)){
            C dp[1024];dp[0]={};
            for(int s=1;s<1024;s++){
                dp[s].fill(2000);
                for(int j=0;j<10;j++)if(s>>j&1){
                    int b=s^(1<<j);
                    edge[b][j]=step(m,b,j);
                    take(dp[s],add(dp[b],edge[b][j]));
                }
            }
            auto eval=[](auto o){
                int s=0;C x={};
                for(int k=0;k<10;k++){
                    int j=o[k];
                    x=add(x,edge[s][j]);s|=1<<j;
                }
                return x;
            };
            array<int,10> o={0,1,2,3,4,5,6,7,8,9};
            auto sorted=eval(o),ids=eval(id);
            C best={2000,2000,2000};
            int num=0;
            do{
                if(o[0]>=0){
                    take(best,eval(o));num++;
                }
                // Enumerate all ten labels but evaluate just one representative
                // per orbit by forcing equal-height columns to appear in order.
                bool skip=true;
                while(skip){
                    if(!next_permutation(o.begin(),o.end())){o[0]=-1;break;}
                    int pos[10];
                    for(int i=0;i<10;i++)pos[o[i]]=i;
                    skip=pos[2]>pos[3]||pos[3]>pos[4]||pos[8]>pos[9];
                }
            }while(o[0]>=0);
            assert(best==dp[1023]&&num==302400);
            cout<<m;
            for(auto r:{sorted,ids,best})for(int a:r)cout<<" "<<a;
            cout<<endl;
        }
    }
}
