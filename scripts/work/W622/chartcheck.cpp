// Independently loop over prospective final states and recover the start
// backwards using modular roots. No forward recurrence in this implementation.
#include <iostream>
#include <cassert>
#include <algorithm>
#include <vector>
using namespace std;
int main(){
    int q,j;
    while(cin>>q>>j){
        vector<vector<int>> s(9);
        for(auto &v:s){
            int len;cin>>len;
            while(len--){int t;cin>>t;v.push_back(t);}
            reverse(v.begin(),v.end());
        }
        int d=1;
        while(3*d%(q-1)!=1)d++;
        int root[83]={},inv[83]={};
        for(int i=1;i<q;i++){
            int t=i;
            for(int k=1;k<d;k++)t=t*i%q;
            root[i]=t;
            for(int k=1;k<q;k++)if((i*k)%q==1)inv[i]=k;
        }
        unsigned char undo[83][166][83];
        for(int a=1;a<q;a++)for(int z=0;z<2*q;z++)for(int y=0;y<q;y++)
            undo[a][z][y]=root[(y+2*q-z)*inv[a]%q];
        for(int k=0;k<(j==-2?1:q);k++){
            int digit[83];
            for(int x=0;x<q;x++){
                int square=x*x%q,cube=square*x%q;
                digit[x]=(j==-2?x:j==-1?square+k*x:cube+j*square+k*x)%q;
            }
            for(int a=1;a<q;a++){
                int count[9]={};
                for(int shift=0;shift<q;shift++){
                    unsigned char starts[2][83];
                    for(int panel=0;panel<2;panel++){
                        auto v=starts[panel];
                        for(int y=0;y<q;y++)v[y]=y;
                        for(int x:s[panel]){
                            auto t=undo[a][digit[x]+shift];
                            for(int y=0;y<q;y++)v[y]=t[v[y]];
                        }
                    }
                    count[0]+=q;
                    for(int y=0;y<q;y++)if(starts[0][y]==starts[1][y]){
                        count[1]++;
                        for(int panel=2;panel<9;panel++){
                            int v=y;
                            for(int x:s[panel])v=undo[a][digit[x]+shift][v];
                            if(v!=starts[0][y])break;
                            count[panel]++;
                        }
                    }
                }
                for(int n:count)cout<<n<<' ';
                cout<<'\n';
            }
        }
        cout.flush();
    }
}
