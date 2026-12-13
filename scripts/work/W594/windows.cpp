// Case per line: runo number and space-separated ranks. Two independent paths.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Deck=array<unsigned char,82>;
struct Path {
    int wrong=0, bad=0;
    bool step(int i,int x,int y){
        if(!wrong && x!=y) wrong=i;
        if(y>=29){bad=i;return true;}
        return false;
    }
};
Deck id, jump[64];
Path physical(const int *x,int a,int b){
    Deck t=id, r=id, inv=id;
    Path p;
    for(int i=1;i<=97;i++){
        int u=x[i], z=t[u], v=inv[z];
        if(p.step(i,u,v)) break;
        swap(t[u],t[jump[a][u]]);
        int j=jump[b][v];
        swap(inv[z],inv[r[j]]);
        swap(r[v],r[j]);
    }
    return p;
}
Path relative(const int *x,int a,int b){
    Deck f=id,g=id;
    Path p;
    for(int i=1;i<=97;i++){
        int u=x[i], v=f[u];
        if(p.step(i,u,v)) break;
        int s=jump[a][u], w=jump[b][v];
        swap(f[u],f[g[w]]);
        swap(g[v],g[w]);
        swap(g[f[u]],g[f[s]]);
        swap(f[u],f[s]);
    }
    return p;
}
int main(){
    clock_t start=clock();
    iota(id.begin(),id.end(),0);
    int k=0;
    for(int a:{2,3,5,7,9,11,13,17}) for(int b=1;b<=8;b++){
        for(int i=0;i<82;i++) jump[k][i]=(a*i+b)%82;
        ++k;
    }
    int rune,n;
    long long hist[2][98]={};
    int best[2]={};
    while(cin>>rune>>n){
        vector<int> t(n);
        for(int &x:t) cin>>x;
        for(int s=0;s+98<=n;s++){
            for(int a=0;a<64;a++) for(int b=0;b<64;b++) if(a!=b){
                Path p=physical(t.data()+s,a,b),q=relative(t.data()+s,a,b);
                assert(p.wrong==q.wrong && p.bad==q.bad);
                for(int j:{0,1}){
                    int v=j?p.bad:p.wrong;
                    hist[j][v]++;
                    if(v>best[j]||!v){
                        best[j]=max(best[j],v);
                        cout<<"W "<<j<<" "<<v<<" "<<rune<<" "<<s<<" "<<a<<" "<<b<<"\n";
                    }
                }
            }
        }
    }
    for(auto &h:hist){
        cout<<"H";
        for(auto v:h) cout<<" "<<v;
        cout<<"\n";
    }
    cout<<"C "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
