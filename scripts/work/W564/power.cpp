#include <algorithm>
#include <cassert>
#include <iostream>
using namespace std;
int main(){
    int n[9],letter[83],c[135],p[135];
    for(int &v:n)cin>>v;
    for(int &v:letter)cin>>v;
    int s,l;
    while(cin>>s>>l){
        int best[8]={};
        for(int size:n){
            for(int j=0;j<size;j++)cin>>c[j];
            assert(cin);
            for(int i=0;i<8;i++){
                int a=(i&2)?1:-1,b=(i&1)?1:-1;
                int *src=i>=4?p:c;
                int run=0;
                for(int k=0;k<size;k++){
                    p[k]=(166+c[k]-a*(k>=s?src[k-s]:24)-b*(k>=l?src[k-l]:24))%83;
                    run=letter[p[k]]?run+1:0;
                    best[i]=max(run,best[i]);
                }
            }
        }
        for(int v:best)cout<<v<<' ';
        cout<<'\n';
    }
}
