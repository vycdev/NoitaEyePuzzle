// Backwards predecessor of P' uses v such that g(v)=P'(f(x)).
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using P=string;
P identity, maps[64], f,g,pre[82],witness;
int states;
unordered_map<P,string> front[4];

void extend(P &p,int depth,string &path){
    if(depth==3) return;
    for(int x=0;x<29;x++){
        int v=p[x];
        if(v>=29) continue;
        ++states;
        int j=p.find(char(g[v]));
        swap(p[x],p[j]);
        swap(p[x],p[(int)f[x]]);
        if(p!=identity){
            path.push_back(x);
            if(front[depth+1].emplace(p,path).second)
                extend(p,depth+1,path);
            path.pop_back();
        }
        swap(p[x],p[(int)f[x]]);
        swap(p[x],p[j]);
    }
}
bool back(P &p,int need,int d,string &tail){
    if(!d){
        auto it=front[need].find(p);
        if(it==front[need].end()) return false;
        witness=it->second+string(tail.rbegin(),tail.rend());
        return true;
    }
    for(int x=0;x<29;x++){
        for(int v:pre[(int)p[(int)f[x]]]){
            ++states;
            int k=p.find(char(v));
            swap(p[k],p[(int)f[x]]);
            swap(p[x],p[(int)f[x]]);
            tail.push_back(x);
            if(p!=identity && back(p,need,d-1,tail)) return true;
            tail.pop_back();
            swap(p[x],p[(int)f[x]]);
            swap(p[k],p[(int)f[x]]);
        }
    }
    return false;
}

// Independent direct enumeration on two actual decks. Stop at a shortest hit.
int brute(){
    P a=identity,b=identity;
    int best=4;
    for(int i=0;i<29;i++){
        swap(a[i],a[(int)f[i]]);
        swap(b[i],b[(int)g[i]]);
        if(a!=b) for(int j=0;j<29;j++){
            int u=b.find(a[j]);
            if(u>=29) continue;
            swap(a[j],a[(int)f[j]]);
            swap(b[u],b[(int)g[u]]);
            if(a==b) return 2;
            if(best==4) for(int k=0;k<29;k++){
                int v=b.find(a[k]);
                if(v>=29) continue;
                swap(a[k],a[(int)f[k]]);
                swap(b[v],b[(int)g[v]]);
                if(a==b) best=3;
                swap(a[k],a[(int)f[k]]);
                swap(b[v],b[(int)g[v]]);
            }
            swap(a[j],a[(int)f[j]]);
            swap(b[u],b[(int)g[u]]);
        }
        swap(a[i],a[(int)f[i]]);
        swap(b[i],b[(int)g[i]]);
    }
    return best;
}
int main(){
    clock_t start=clock();
    for(int i=0;i<82;i++) identity.push_back(i);
    int m=0;
    for(int a:{2,3,5,7,9,11,13,17}) for(int b=1;b<=8;b++){
        for(int x=0;x<82;x++) maps[m].push_back((a*x+b)%82);
        ++m;
    }
    // Role reversal gives the other direction with a bijection of excursions.
    for(int i=0;i<64;i++) for(int j=i+1;j<64;j++){
        f=maps[i];g=maps[j];
        for(auto &v:pre) v.clear();
        for(int x=0;x<29;x++) pre[(int)g[x]].push_back(x);
        states=0;
        for(auto &v:front) v.clear();
        P p=identity;
        string path;
        extend(p,0,path);
        assert(p==identity);
        witness.clear();
        for(int k=2;k<=6;k++)
            if(back(p,(k+1)/2,k/2,path)) break;
        int n=witness.size();
        assert(brute()==(n && n<=3?n:4));
        assert(states<=5000000);
        cout<<i<<" "<<j<<" "<<states;
        for(int x:witness) cout<<" "<<x;
        cout<<"\n";
    }
    cerr<<"cpu "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
