// Reading backwards, compare E1 to W1 by a fixed point of the path
// along E1 then undoing W1. No vector intrinsics or shared kernel.
#include <iostream>
#include <vector>
#include <algorithm>
#include <numeric>
#include <cassert>
using namespace std;
int main(){
    int q,first,last,start,stop;
    while(cin>>q>>first>>last>>start>>stop){
        vector<vector<int>> p(9);
        for(auto &r:p){
            int n;cin>>n;
            r.resize(n);for(int &x:r)cin>>x;
        }
        reverse(p[0].begin(),p[0].end());
        for(int j=2;j<9;j++)reverse(p[j].begin(),p[j].end());
        int power[83][83];
        for(int i=0;i<q;i++){
            power[i][0]=1;
            for(int j=1;j<q;j++)power[i][j]=power[i][j-1]*i%q;
        }
        for(int e=first;e<last;e++)if(gcd(e,q-1)==1)
        for(int k=start;k<stop;k++)if(gcd(k,q-1)==1)
        for(int c=1;c<q;c++){
            unsigned char forward[166][83],inverse[166][83];
            for(int z=0;z<2*q;z++)for(int h=0;h<q;h++){
                int y=(c*power[h][e]+z)%q;
                forward[z][h]=y;
                inverse[z][y]=h;
            }
            int counts[9]={};
            for(int b=0;b<q;b++){
                unsigned char t[83],y[83];
                for(int i=0;i<q;i++)t[i]=i;
                for(int x:p[0]){
                    auto f=forward[power[x][k]+b];
                    for(int i=0;i<q;i++)t[i]=f[t[i]];
                }
                copy(t,t+q,y);
                for(int x:p[1]){
                    auto f=inverse[power[x][k]+b];
                    for(int i=0;i<q;i++)t[i]=f[t[i]];
                }
                counts[0]+=q;
                for(int i=0;i<q;i++)if(t[i]==i){
                    counts[1]++;
                    for(int j=2;j<9;j++){
                        int h=i;
                        for(int x:p[j])h=forward[power[x][k]+b][h];
                        if(h!=y[i])break;
                        counts[j]++;
                    }
                }
            }
            for(int n:counts)cout<<n<<' ';
            cout<<'\n';
        }
        cout.flush();
    }
}
