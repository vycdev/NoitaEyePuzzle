// Reduced blind score census. Values in millionths of a natural log unit.
#include <algorithm>
#include <array>
#include <cassert>
#include <climits>
#include <ctime>
#include <iostream>
#include <string>
using namespace std;
constexpr int L[9]={98,102,117,101,136,123,118,119,113};
constexpr int LM=30*30*30*30;
constexpr int BAD=20723265;
static int price[2][LM],opening[2][27000];
struct Worst {
    int diff=INT_MIN,r=0,i=0,lang=0;
};
Worst result[4][8][15][8][9];
int starts[4][9];
struct Table {
    int cost[29],index[29],order[29];
    Table(){
        for(int i=0;i<29;++i) cost[i]=-i,index[i]=order[i]=i;
    }
    void update(int x,int i,int step) {
        int p=cost[x]+=step;
        while(i && cost[order[i-1]]<p) {
            int y=order[i-1];
            order[i]=y;index[y]=i;--i;
        }
        order[i]=x;index[x]=i;
    }
};
int weight[15][8][29],value_[15][29];
void process(int lang,int r,const string &s,int delta) {
    int band=2*lang+(r>=21),D=delta+7;
    for(int i=0;i+98<=s.size();++i) {
        int n=min(136,int(s.size())-i);
        int actual[136]={},source[136],which[136],newletter[136],seen=0;
        for(int t=0;t<n;++t) {
            int x=source[t]=s[i+t]-65;
            if(t>=3) {
                int q=((source[t-3]*30+source[t-2])*30+source[t-1])*30+x;
                actual[t]=actual[t-1]+price[lang][q]+1;
            }
            if(t) {
                newletter[t]=!(seen&(1<<x));
                seen|=1<<x;
            }
        }
        if(!delta) for(int j=0;j<9;++j) starts[band][j]+=L[j]<=n;
        for(int b=0;b<8;++b) {
            Table enc;
            for(int t=1;t<n;++t) {
                int x=source[t],z=enc.index[x];
                which[t]=z;
                enc.update(x,z,weight[7][b][x]);
            }
            for(int v=0;v<8;++v) {
                if(!delta && v==b) continue;
                Table dec;
                int tail=0;
                long long en=0,fi=0;
                auto row=result[band][b][D][v];
                for(int t=1;t<n;++t) {
                    int z=which[t];
                    int x=newletter[t]?source[t]:dec.order[z];
                    dec.update(x,z,weight[D][v][x]);
                    int q=tail*30+value_[D][x];
                    tail=q%27000;
                    if(t<4) {
                        if(t==3) en=opening[0][q],fi=opening[1][q];
                        continue;
                    }
                    en+=price[0][q];
                    fi+=price[1][q];
                    if(t<97)continue;
                    int j=-1;
                    switch(t+1) {
                        case 98:j=0;break; case 102:j=1;break;
                        case 117:j=2;break; case 101:j=3;break;
                        case 136:j=4;break; case 123:j=5;break;
                        case 118:j=6;break; case 119:j=7;break;
                        case 113:j=8;break; default:continue;
                    }
                    long long diff=actual[t]-min(en,fi);
                    if(diff>row[j].diff) row[j]={int(diff),r,i,int(fi<en)};
                }
            }
        }
    }
}
int main(int argc,char **argv){
    for(int l=0;l<2;++l) {
        fill(price[l],price[l]+LM,BAD);
        for(int a=0;a<29;++a)for(int b=0;b<29;++b)
            for(int c=0;c<29;++c)for(int d=0;d<29;++d)
                cin>>price[l][((a*30+b)*30+c)*30+d];
        for(int t=0;t<27000;++t) {
            int v=BAD;
            for(int h=0;h<29;++h) v=min(v,price[l][h*27000+t]);
            opening[l][t]=v;
        }
    }
    for(int d=0;d<15;++d)for(int x=0;x<29;++x) {
        int y=(x+d+75)%82;
        value_[d][x]=min(y,29);
        for(int b=0;b<8;++b) weight[d][b][x]=32*(1+(y+b+1)%9);
    }
    string book[2][26],name;
    int r;
    while(cin>>name>>r)cin>>book[name=="FI"][r];
    for(int j=1;j<argc;++j){
        int delta=stoi(argv[j]);
        for(int l=0;l<2;++l)for(int i=17;i<=25;++i) {
            assert(book[l][i].size()>=136);
            process(l,i,book[l][i],delta);
            if(double(clock())/CLOCKS_PER_SEC>2090) {
                cout<<"cap "<<delta<<" "<<l<<" "<<i<<endl;
                return 0;
            }
        }
        for(int h=0;h<4;++h)for(int b=0;b<8;++b)for(int v=0;v<8;++v) {
            if(delta==0 && b==v)continue;
            cout<<delta<<" "<<h<<" "<<b+1<<" "<<v+1;
            for(auto &w:result[h][b][delta+7][v])cout<<" "<<w.diff<<" "<<w.r<<" "<<w.i<<" "<<w.lang;
            cout<<"\n";
        }
        cout<<"cpu "<<delta<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
}
