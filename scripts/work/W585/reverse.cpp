// Backward value functions over the entire carry cube, including unreachable states.
// Synthesize the tables by emitting all ranks, with no division by the digit.
#include <algorithm>
#include <cassert>
#include <iostream>
using namespace std;

int main(){
    int n,m,b,ok[83],len[3],w[3][135];
    while(cin>>n>>m>>b){
        for(int &v:ok) cin>>v;
        int T=0, size=1;
        for(int i=0;i<n;i++){
            cin>>len[i];
            T=max(T,len[i]);
            size*=11;
            for(int j=0;j<len[i];j++) cin>>w[i][j];
        }
        int a[1331]={},f[1331];
        for(int t=T-1;t>=0;t--){
            fill_n(f,size,999);
            for(int d=1;d<=9;d++){
                if(m==6 && (d==3 || d==6 || d==9)) continue;
                for(int offset=0;offset<=1;offset++){
                    if(b<2 && offset!=b) continue;
                    int move[3][11]={},fee[3][11]={};
                    for(int i=0,unit=1;i<n;i++,unit*=11) if(t<len[i]){
                        int count=0;
                        for(int p=0;p<83;p++){
                            int v=p*d+offset*t;
                            int h=(w[i][t]+166-v%83)%83;
                            if(h<=10){
                                move[i][h]=unit*((v+h)/83);
                                fee[i][h]=!ok[p];
                                count++;
                            }
                        }
                        assert(count==11);
                    }
                    int idx=0;
                    for(int z=0;z<(n>2?11:1);z++) for(int y=0;y<(n>1?11:1);y++){
                        int loc=move[2][z]+move[1][y],add=fee[2][z]+fee[1][y];
                        for(int x=0;x<11;x++,idx++)
                            f[idx]=min(f[idx],a[loc+move[0][x]]+add+fee[0][x]);
                    }
                }
            }
            copy_n(f,size,a);
        }
        cout<<a[0]<<'\n';
    }
}
