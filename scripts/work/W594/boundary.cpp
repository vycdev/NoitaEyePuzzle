#include <vector>
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
using namespace std;
using B=bitset<82>;
using P=array<int,82>;
using L=array<unsigned char,30>;
B can[64][82];
int main(){
    clock_t start=clock();
    int n,m=0;
    cin>>n;
    P f[64];
    for(int a:{2,3,5,7,9,11,13,17}) for(int b=1;b<=8;b++){
        for(int x=0;x<n;x++) f[m][x]=(a*x+b)%82;
        for(int x=0;x<82;x++){
            B v;v[x]=1;
            for(;;){
                B old=v;
                for(int y=0;y<n;y++) if(v[y] || v[f[m][y]]) v[y]=v[f[m][y]]=1;
                if(old==v) break;
            }
            can[m][81-x]=v;
        }
        m++;
    }
    int r,size;
    long long hit[31]={};
    while(cin>>r>>size){
        vector<int> t(size); for(auto &x:t) cin>>x;
        for(int s=0;s+24<=size;s++){
            L seq[64]={},pat[64]={};
            int order[64];
            int len=min(30,size-s);
            for(int k=0;k<64;k++){
                order[k]=k;
                P d,name={};
                iota(d.rbegin(),d.rend(),0);
                for(int l=0;l<len;l++){
                    int x=t[s+l],v=d[x];
                    seq[k][l]=v;
                    if(!name[v]) name[v]=l+1;
                    pat[k][l]=name[v];
                    swap(d[x],d[f[k][x]]);
                }
            }
            sort(order,order+64,[&](int a,int b){return pat[a]<pat[b];});
            for(int u=0;u<64;u++) for(int v=u+1;v<64;v++){
                int a=order[u],b=order[v];
                if(!equal(pat[a].begin(),pat[a].begin()+24,pat[b].begin())) break;
                B free;free.set();
                for(int l=0;l<len;l++){
                    if(pat[a][l]!=pat[b][l]) break;
                    if(pat[a][l]==l+1){
                        auto options=free&can[a][seq[a][l]]&can[b][seq[b][l]];
                        if(!options.any()) break;
                        int k=81;while(!options[k])--k;
                        free[k]=0;
                    }
                    if(l>=23)hit[l+1]++;
                }
            }
        }
    }
    for(int l=24;l<=30;l++) cout<<hit[l]<<" ";
    cout<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
