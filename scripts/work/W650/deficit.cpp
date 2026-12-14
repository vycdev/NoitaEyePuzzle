#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
using M=unsigned __int128;
using Layers=array<M,10>;
struct Depth{
    Layers bits;
    int loss;
};
int n[9],c[9][135],h[9],pos[9],attempts,budget;
int seq[2][9]={{3,1,7,5,8,2,6,0,4},{1,3,7,8,5,6,2,4,0}};
M allowed[83];
Depth state[10][14];
vector<int> paths[9];
Clock::time_point begin_;
bool timed(){return chrono::duration<double>(Clock::now()-begin_).count()>575;}
bool extend(int a,int t){
    int i=seq[0][a];
    int total=0;
    for(int d=0;d<14;d++){
        auto& next=state[a+1][d];
        auto& old=state[a][d];
        M ok=d<h[i]?allowed[c[i][t+d]]:~M(0);
        next.loss=old.loss+int(!(old.bits[old.loss]&ok));
        total+=next.loss;
        if(total>budget)return false;
        int stop=min(a+1,budget);
        for(int e=next.loss;e<=stop;e++){
            M keep=e<=a?old.bits[e]&ok:ok;
            M omit=e>old.loss?old.bits[e-1]:0;
            next.bits[e]=keep|omit;
        }
        assert(next.bits[next.loss]);
    }
    return true;
}
bool replay(int a){
    int sum=0;
    for(int d=0;d<14;d++){
        int x[9],m=0;
        for(int j=0;j<=a;j++){
            int i=seq[1][j];
            if(h[i]>d)x[m++]=c[i][pos[i]+d];
        }
        int best=m;
        for(int p=0;p<m&&best;p++){
            int miss=0;
            for(int q=0;q<m;q++)miss+=(83+x[q]-x[p])%83>=30;
            best=min(best,miss);
        }
        sum+=best;
        if(sum>budget)return false;
    }
    return true;
}
int walk(int a,bool alt){
    if(a==9)return 1;
    int i=seq[alt][a];
    for(int t:paths[i]){
        if(attempts==40000000||(!(attempts%65536)&&timed()))return -1;
        attempts++;
        pos[i]=t;
        if(alt?replay(a):extend(a,t)){
            int r=walk(a+1,alt);if(r)return r;
        }
    }
    return 0;
}
int main(){
    begin_=Clock::now();
    for(int x=0;x<83;x++)for(int l=0;l<30;l++)
        allowed[x]|=M(1)<<((x+83-l)%83);
    for(auto& d:state[0])d.bits[0]=(M(1)<<83)-1;
    // Controlled deficits: identical labels except one outlier on e depths.
    for(int e=0;e<=10;e++){
        for(int i=0;i<9;i++){
            h[i]=10;paths[i]={0};
            for(int d=0;d<10;d++)c[i][d]=(i==7&&d<e)?40:0;
        }
        for(budget=0;budget<=e;budget++)for(bool alt:{false,true}){
            attempts=0;assert(walk(0,alt)==int(budget==e));
        }
    }
    for(int i=0;i<9;i++){
        cin>>n[i];for(int t=0;t<n[i];t++)cin>>c[i][t];
    }
    bool done[10]={};
    for(budget=0;budget<=10;budget++)for(int j:{0,1,2,5,6,7,8})if(!done[j]){
        cout<<j<<" "<<budget;
        int s[2];
        for(int alt=0;alt<2;alt++){
            for(int i=0;i<9;i++){
                int q=n[i]/10,r=n[i]%10;
                h[i]=q+(j<r);
                set<int> ts;
                if(!alt){
                    int a=r-(j<r);
                    for(int l=0;l<=a;l++)for(int b=0;b<=9-a;b++)ts.insert(l*(q+1)+b*q);
                }else{
                    for(int b=0;b<1024;b++)if(!(b&(1<<j))){
                        int t=n[i]-h[i];
                        for(int k=0;k<10;k++)if(b&(1<<k))t-=(n[i]+9-k)/10;
                        ts.insert(t);
                    }
                }
                paths[i].assign(ts.begin(),ts.end());
            }
            attempts=0;s[alt]=walk(0,alt);cout<<" "<<s[alt]<<" "<<attempts;
        }
        cout<<endl;
        if(s[0]!=-1&&s[1]!=-1)assert(s[0]==s[1]);
        done[j]=s[0]!=0||s[1]!=0;
        if(timed())return 0;
    }
}
