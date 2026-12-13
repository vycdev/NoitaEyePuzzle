// Scalar shortest paths in a projected product of one, two or three readers.
// No backpointers. Fixed radix 11 covers all carries through t=134.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;

constexpr int S = 1331, INF = 2000;
struct Edge { int next, cost; };
Edge tab[2][135][10][3][11];
int legal[83];
int length_[3], cipher[3][135];

int cost(int n, int digits, int mode) {
    int T = *max_element(length_,length_+n);
    assert(n>=1 && n<=3 && T<=135);
    int nd = 0, choice[18][2];
    for(int b=0;b<=1;b++) if(mode==2 || mode==b)
        for(int d=1;d<=9;d++) if(digits==9 || d==1 || d==2 || d==4 || d==5 || d==7 || d==8){
            choice[nd][0]=b;
            choice[nd++][1]=d;
            for(int t=0;t<T;t++) for(int j=0;j<n;j++)
                for(int h=0;h<=10;h++){
                    if(t>=length_[j]) {tab[b][t][d][j][h]={0,0}; continue;}
                    int y=h+b*t-cipher[j][t];
                    int q=0;
                    while(83*q<y || (83*q-y)%d) ++q;
                    int p=(83*q-y)/d;
                    assert(q<=10 && p>=0 && p<83);
                    tab[b][t][d][j][h]={q,1-legal[p]};
                }
        }
    array<int,S> old,now;
    old.fill(INF);
    old[0]=0;
    for(int t=0;t<T;t++){
        now.fill(INF);
        for(int state=0;state<S;state++) if(old[state]!=INF){
            for(int k=0;k<nd;k++){
                auto &e=tab[choice[k][0]][t][choice[k][1]];
                int h=state, dst=0, v=old[state];
                for(int j=0,unit=1;j<n;j++,unit*=11){
                    Edge x=e[j][h%11];
                    dst+=unit*x.next;
                    v+=x.cost;
                    h/=11;
                }
                now[dst]=min(now[dst],v);
            }
        }
        old=now;
    }
    return *min_element(old.begin(),old.end());
}

int main(){
    int n,digits,mode;
    while(cin>>n>>digits>>mode){
        for(int &x:legal) cin>>x;
        for(int j=0;j<n;j++){
            cin>>length_[j];
            for(int t=0;t<length_[j];t++) cin>>cipher[j][t];
        }
        cout<<cost(n,digits,mode)<<'\n';
    }
}
