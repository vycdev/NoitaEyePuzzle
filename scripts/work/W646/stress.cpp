// Sum of within-panel log probabilities. Maximize heads per panel for rival only.
#include <iostream>
#include <algorithm>
#include <cmath>
#include <cassert>
#include <ctime>
#include <iomanip>
using namespace std;
constexpr int cube=27000;
int cnt[2][30*cube],tot[2][cube];
double val[2][30*cube],best[2][cube];
void initialize(){
    for(int l=0;l<2;l++){
        int n=l?29:26,k;
        cin>>k;
        while(k--){
            int a,b,c,d,x;cin>>a>>b>>c>>d>>x;
            int j=(a*30+b)*30+c;
            cnt[l][j*30+d]=x;tot[l][j]+=x;
        }
        fill(best[l],best[l]+cube,-1e9);
        for(int i=0;i<30*cube;i++){
            int mx=max({i/cube,(i/900)%30,i/30%30,i%30});
            val[l][i]=log(mx>=n?1e-9:double(1+cnt[l][i])/(n+tot[l][i/30]));
            if(i<29*cube)best[l][i%cube]=max(best[l][i%cube],val[l][i]);
        }
    }
}
int w[136],z[136],n;
int inv(int t,int v,int u){return (v-(v>u)+3280-17*t)%82;}
double score(int key,int h,int lang){
    int a=1+key/8,b=1+key%8;
    int x[136]={};
    int j=0;
    double en=0,fi=0;
    for(int t=1;t<n;t++){
        int ref=t-1-(x[t-1]+a)%13;
        x[t]=(z[t]+820-a-b*x[max(ref,0)])%82;
        j=j%cube*30+min(x[t],29);
        if(t==3){
            en=h<0?best[0][j]:val[0][j+h*cube];
            fi=h<0?best[1][j]:val[1][j+h*cube];
        }
        if(t>3){en+=val[0][j];fi+=val[1][j];}
    }
    return lang==0?en:lang==1?fi:max(en,fi);
}
int main(){
    initialize();
    cout<<setprecision(16);
    int k,h,l;
    while(cin>>k>>h>>l>>n){
        for(int i=0;i<n;i++)cin>>w[i];
        for(int i=1;i<n;i++)z[i]=inv(i,w[i],w[i-1]);
        double delta[64],clean[64];
        int pos[64]={},rep[64]={};
        double truth=score(k,h,l);
        for(int p=0;p<64;p++){
            clean[p]=delta[p]=truth-score(p,-1,-1);
        }
        int edits=0;
        for(int t=1;t<n;t++){
            int old=z[t],next=t+1<n?z[t+1]:0;
            for(int y=0;y<83;y++)if(y!=w[t]&&y!=w[t-1]&&(t+1==n||y!=w[t+1])){
                edits++;
                z[t]=inv(t,y,w[t-1]);
                if(t+1<n)z[t+1]=inv(t+1,w[t+1],y);
                double baseline=score(k,h,l);
                for(int p=0;p<64;p++)if(p!=k){
                    double gap=baseline-score(p,-1,-1);
                    if(gap<delta[p]){
                        delta[p]=gap;pos[p]=t;rep[p]=y;
                    }
                }
            }
            z[t]=old;if(t+1<n)z[t+1]=next;
        }
        cout<<edits<<"\n";
        for(int p=0;p<64;p++)if(p!=k)
            cout<<p<<" "<<clean[p]<<" "<<delta[p]<<" "<<pos[p]<<" "<<rep[p]<<"\n";
        cout.flush();
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
