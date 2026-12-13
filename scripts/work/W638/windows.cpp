#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <string>
using namespace std;
struct Order {
    int cost[29]={},order[29],index[29];
    Order(){for(int j=0;j<29;++j) order[j]=index[j]=j;}
    int promote(int x,int b){
        cost[x]+=32*(1+(x+b)%9);
        int i=index[x];
        while(i>0) {
            int y=order[i-1];
            if(cost[y]-y>cost[x]-x) break;
            order[i]=y;index[y]=i;--i;
        }
        order[i]=x;
        return index[x]=i;
    }
};
constexpr int lens[]={98,102,117,101,136,123,118,119,113};
int delay[2][4][8][8][137],hits[2][4][8][8][9];
int worst[2][4],site[2][4][4];
int main() {
    string l,s;int r;
    while(cin>>l>>r>>s){
        int band=2*(l=="FI")+(r>=21);
        for(int start=0;start+98<=s.size();++start){
            int end=min(136,int(s.size())-start);
            int f[2][8][8]={};
            Order states[8];
            int counts[29]={},before[8],after[8];
            int remaining=56;
            for(int t=1;t<end && remaining;t++) {
                int x=s[start+t]-65;
                for(int b=0;b<8;++b){
                    before[b]=states[b].index[x];
                    after[b]=states[b].promote(x,b+1);
                }
                // Independent direct rank via all weighted comparisons.
                for(int b=0;b<8;++b) {
                    int u=0,v=0,z=1+(x+b+1)%9;
                    for(int y=0;y<29;++y) if(y!=x) {
                        int h=counts[y]*(1+(y+b+1)%9)+(y<x);
                        u+=h>counts[x]*z;
                        v+=h>(counts[x]+1)*z;
                    }
                    assert(u==before[b] && v==after[b]);
                    for(int j=0;j<b;++j) {
                        if(!f[0][j][b] && after[b]!=after[j]) { f[0][j][b]=t;--remaining; }
                        if(!f[1][j][b] && before[b]!=before[j]) { f[1][j][b]=t;--remaining; }
                    }
                }
                ++counts[x];
            }
            for(int mode=0;mode<2;++mode)for(int a=0;a<8;++a)for(int b=a+1;b<8;++b) {
                int d=f[mode][a][b];
                delay[mode][band][a][b][d]++;
                if(d>worst[mode][band]) {
                    worst[mode][band]=d;
                    int *q=site[mode][band];
                    q[0]=r;q[1]=start;q[2]=a+1;q[3]=b+1;
                }
                for(int i=0;i<9;++i)if(end>=lens[i] && (!d || d>=lens[i])) {
                    ++hits[mode][band][a][b][i];
                    if(mode==1 && i==0) cout<<"hit "<<band<<" "<<r<<" "<<start<<" "<<a+1<<" "<<b+1<<" "<<end<<" "<<d<<"\n";
                }
            }
        }
    }
    for(int m=0;m<2;++m)for(int h=0;h<4;++h) {
        cout<<"worst "<<m<<" "<<h<<" "<<worst[m][h];
        for(auto v:site[m][h])cout<<" "<<v;
        cout<<"\n";
        for(int a=0;a<8;++a) for(int b=a+1;b<8;++b) {
            cout<<"pair "<<m<<" "<<h<<" "<<a+1<<" "<<b+1;
            for(int i:hits[m][h][a][b])cout<<" "<<i;
            for(int i:delay[m][h][a][b])cout<<" "<<i;
            cout<<"\n";
        }
    }
    cout<<"cpu "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
