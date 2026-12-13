#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Row=vector<int>;
using Panel=array<Row,9>;

int main(){
    int p,mode,arm,A,B,H,Y;
    // mode 0 full-match only, 1 all panels, 2 all panels plus tiny tables
    while(cin>>p>>mode>>arm>>A>>B>>H>>Y){
        Panel s;
        for(auto &r:s){
            int n; cin>>n; assert(n>0);
            r.resize(n);
            for(int &x:r){cin>>x; assert(x>=0 && x<p);}
        }
        assert(cin && p<=83);
        int cube[166],root[83]={},delta[83];
        for(int i=0;i<2*p;i++){
            cube[i]=i*i*i%p;
            root[cube[i]]=i%p;
        }
        for(int i=0;i<p;i++) assert(cube[root[i]]==i);
        long long hist[10]={},prefix[10]={};
        bool found=false;
        for(int a=1;a<p;a++) for(int b=0;b<p;b++){
            for(int i=0;i<p;i++)delta[i]=(a*i+b)%p;
            auto run=[&](int h,const Row &r){
                if(arm%2==0){
                    for(int x:r) h=cube[h+delta[x]];
                }else{
                    for(int x:r) h=(cube[h]+delta[x])%p;
                }
                return h;
            };
            for(int h=0;h<p;h++){
                int y=run(h,s[0]),mask=1,n=1;
                prefix[1]++;
                for(int j=1;j<9;j++){
                    if(run(h,s[j])==y){
                        mask|=1<<j;
                        n++;
                        if(n==j+1)prefix[n]++;
                    }else if(!mode)break;
                }
                if(mode)hist[n]++;
                if(mode==2)cout<<mask<<' '<<y<<' ';
                if(n==9){
                    for(auto &r:s){
                        int k=y;
                        for(auto it=r.rbegin();it!=r.rend();it++){
                            int d=delta[*it];
                            k=arm%2 ? root[(k+p-d)%p] : (root[k]+p-d)%p;
                        }
                        assert(k==h);
                    }
                    if(a==A && b==B && h==H && y==Y)found=true;
                }
            }
        }
        assert(!A || found);
        for(int j=1;j<=9;j++)cout<<prefix[j]<<' ';
        for(int j=1;j<=9;j++)cout<<hist[j]<<' ';
        cout<<found<<endl;
    }
}
