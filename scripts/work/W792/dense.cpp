// Plan a selector order without solving any equations. Maximize expected
// equation surplus with allowances for unused H and slope columns.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <iostream>
#include <random>
#include <set>
#include <vector>
using namespace std;
struct Event {int a,o,g,d,s;};
vector<Event> rows[82];
double score(const vector<int>& order, int k){
    int T[82]={}, H[82]={}, G[83][3]={}, D[83]={};
    Event buf[1100];
    int m=0;
    for(int i=0;i<k;++i) for(auto e:rows[order[i]]){
        ++T[e.a]; ++H[e.o];
        if(!G[e.g][e.d]++) ++D[e.g];
        buf[m++]=e;
    }
    double surplus=m;
    for(int t:T) surplus-=(t>0);
    for(int d:D) surplus-=min(2,d);
    int last[82]={}, count[82]={};
    for(int i=0;i<m;++i){
        auto e=buf[i];
        if(last[e.o]!=e.s+1){last[e.o]=e.s+1;++count[e.o];}
    }
    for(int h:count) surplus-=2.0-2.0/(1<<min(26,h));
    return surplus;
}
int main(){
    int n,k,rounds;
    cin>>n>>k>>rounds;
    set<array<int,5>> seen;
    while(n--){
        Event e; cin>>e.a>>e.s>>e.o>>e.g>>e.d;
        if(seen.insert({e.a,e.s,e.o,e.g,e.d}).second) rows[e.s].push_back(e);
    }
    vector<int> origin;
    for(int s=0;s<82;++s) if(!rows[s].empty()) origin.push_back(s);
    sort(origin.begin(),origin.end(),[](int a,int b){
        return rows[a].size()!=rows[b].size()?rows[a].size()>rows[b].size():a<b;
    });
    assert(k>1 && k<int(origin.size()));
    auto best=origin;
    double record=score(best,k);
    mt19937 gen(792);
    for(int it=0;it<rounds;++it){
        auto x=(it%2?best:origin);
        double value=score(x,k);
        for(int step=0;step<5000;step++){
            double temp=1.6*exp(-step/1250.);
            int i=gen()%k, j=k+gen()%(x.size()-k);
            swap(x[i],x[j]);
            double test=score(x,k);
            if(test>=value || double(gen())/4294967296.<exp((test-value)/temp)){
                value=test;
                if(test>record){record=test;best=x;}
            }else swap(x[i],x[j]);
        }
    }
    // Preserve the best set. Drop least costly ranks for earlier prefixes
    // and extend greedily for later ones.
    for(int i=k-1;i>1;--i){
        double top=-1e9; int pick=i;
        for(int j=0;j<=i;++j){
            swap(best[i],best[j]); double a=score(best,i); swap(best[i],best[j]);
            if(a>top){top=a; pick=j;}
        }
        swap(best[i],best[pick]);
    }
    for(int i=k;i<int(best.size());++i){
        double top=-1e9; int pick=i;
        for(int j=i;j<int(best.size());++j){
            swap(best[i],best[j]); double a=score(best,i+1); swap(best[i],best[j]);
            if(a>top){top=a; pick=j;}
        }
        swap(best[i],best[pick]);
    }
    for(int s:best) cout<<s<<" ";
    cout<<"\n";
    for(int i=18;i<=30;++i) cout<<score(best,i)<<" ";
    cout<<"\n";
}
