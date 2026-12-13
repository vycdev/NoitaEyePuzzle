// Bound total rival score minus true score. Inputs include ceiling costs, in micrologs.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Deck=array<unsigned char,82>;
constexpr int sizes[]={98,101,102,113,117,118,119,123,136};
constexpr long long penalty=20723265;
struct Peak{
    long long value=-9999999999LL;
    int r,s,a,b,t;
};
int main(){
    clock_t start=clock();
    Deck id, jump[64];
    iota(id.begin(),id.end(),0);
    int k=0;
    for(int a:{2,3,5,7,9,11,13,17}) for(int b=1;b<=8;b++){
        for(int i=0;i<82;i++) jump[k][i]=(a*i+b)%82;
        ++k;
    }
    int rune,n;
    long long pairs=0,steps=0,unresolved=0;
    Peak peak[9];
    while(cin>>rune>>n){
        vector<int> t(n),cost(n);
        for(int &x:t) cin>>x;
        for(int &x:cost) cin>>x;
        for(int s=0;s+98<=n;s++){
            long long total[9]={},sum=0;
            int m=0;
            for(int i=3;i<min(n-s,136);i++){
                sum+=cost[s+i];
                if(i+1==sizes[m]) total[m++]=sum;
            }
            int target=(sum+10000+penalty-1)/penalty;
            int end=sizes[m-1];
            for(int a=0;a<64;a++){
                Deck f=id;
                unsigned char z[136];
                for(int i=1;i<end;i++){
                    int x=t[s+i];
                    z[i]=f[x];
                    swap(f[x],f[jump[a][x]]);
                }
                for(int b=0;b<64;b++) if(a!=b){
                    Deck g=id,h=id;
                    int bad=0,last=-9,i=1;
                    ++pairs;
                    for(;i<end;i++){
                        int u=h[z[i]];
                        if(u>=29) last=i;
                        bad+=(i>=4 && i-last<4);
                        if(bad>=target || i==97) break;
                        int v=jump[b][u];
                        h[g[v]]=u; h[z[i]]=v;
                        swap(g[u],g[v]);
                    }
                    steps+=i;
                    if(bad>=target){
                        for(int j=0;j<m;j++){
                            long long delta=total[j]-penalty*bad;
                            if(delta>peak[j].value) peak[j]={delta,rune,s,a,b,i};
                        }
                        continue;
                    }
                    // Rare long survivors. Record exact count at every remaining boundary.
                    int j=0;
                    for(;;){
                        if(i+1==sizes[j]){
                            long long delta=total[j]-penalty*bad;
                            if(delta>peak[j].value) peak[j]={delta,rune,s,a,b,i};
                            if(delta>=-10000){
                                cout<<"U "<<rune<<" "<<s<<" "<<a<<" "<<b<<" "<<i+1<<"\n";
                                ++unresolved;
                            }
                            if(++j==m) break;
                        }
                        int u=h[z[i]],v=jump[b][u];
                        h[g[v]]=u; h[z[i]]=v;
                        swap(g[u],g[v]);
                        ++i; ++steps;
                        if(h[z[i]]>=29) last=i;
                        bad+=i-last<4;
                    }
                }
            }
        }
        cerr<<rune<<" "<<pairs<<" "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
    }
    for(auto w:peak) cout<<"P "<<w.value<<" "<<w.r<<" "<<w.s<<" "<<w.a<<" "<<w.b<<" "<<w.t<<"\n";
    cout<<"C "<<pairs<<" "<<steps<<" "<<unresolved<<" "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
