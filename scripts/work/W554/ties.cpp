// Second mixture traversal: ordinary binary masks, recompute by low-bit recurrence.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>
using namespace std;
constexpr int N=1856;
struct Pair { double x; long long y; };
Pair points[32][9][N],sums[512][N];
bool invalid[32][32][512];
int main(){
    for(auto& step:points) for(auto& panel:step) for(auto& v:panel) cin>>v.x>>v.y;
    int bad;cin>>bad;
    while(bad--){int a,b,m;cin>>a>>b>>m;invalid[a][b][m]=true;}
    assert(cin);
    int certain[5][4]={};
    for(int a=0;a<32;a++) for(int b=a+1;b<32;b++){
        for(int i=0;i<N;i++){
            Pair t{};
            for(int j=0;j<9;j++){t.x+=points[a][j][i].x;t.y+=points[a][j][i].y;}
            sums[0][i]=t;
        }
        for(int m=1;m<=510;m++){
            int j=__builtin_ctz(m),prev=m&(m-1);
            auto& row=sums[m];
            for(int i=0;i<N;i++){
                auto u=sums[prev][i],v=points[a][j][i],w=points[b][j][i];
                row[i]={u.x-v.x+w.x,u.y-v.y+w.y};
            }
            if(invalid[a][b][m])continue;
            int n=__builtin_popcount(m),k=min(n,9-n),major=n>4?b:a;
            int top=0,real=0;
            for(int i=1;i<N;i++){
                if(row[i].y>row[top].y) top=i;
                if(row[i].x>row[real].x) real=i;
            }
            bool step=false,head=false;
            for(int i=0;i<N;i++) if(row[top].y-row[i].y<=2000){
                step|=i/58!=top/58;
                head|=i/2!=top/2;
            }
            int win=top/58;
            int label=step?3:win==major?0:(win==a||win==b)?1:2;
            certain[k][label]++;
            if(!step)assert(real/58==win);
            if(head){
                cout<<a<<" "<<b<<" "<<m<<" "<<label;
                for(int i=0;i<N;i++) if(row[top].y-row[i].y<=2000)cout<<" "<<i;
                cout<<"\n";
            }else assert(real/2==top/2);
        }
    }
    for(int k=1;k<=4;k++){
        cout<<"hist";
        for(int n:certain[k])cout<<" "<<n;
        cout<<"\n";
    }
}
