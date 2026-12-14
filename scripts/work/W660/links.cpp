// Count supporting aligned cells. Compress agreeing sites to equivalence atoms
// and recurse over one row of incompatible atoms at a time.
#include <vector>
#include <array>
#include <map>
#include <algorithm>
#include <cassert>
#include <iostream>
using namespace std;
struct Edge {int i,j,c;};
struct Atom {int c,r,n;};
int maxlinks(const vector<Atom>& v,int k=0,unsigned long long a=0,unsigned long long b=0){
    if(k==int(v.size()))return 0;
    int end=k+1;
    while(end<int(v.size())&&v[end].c==v[k].c)end++;
    int best=maxlinks(v,end,a,b);
    for(int h=k;h<end;h++){
        auto bit=1ULL<<(v[h].r%64);
        if(v[h].r<64?(bit&a):(bit&b))continue;
        best=max(best,v[h].n+maxlinks(v,end,a|(v[h].r<64?bit:0),b|(v[h].r>=64?bit:0)));
    }
    return best;
}
int main(){
    vector<vector<int>> X(9);
    for(auto& row:X){int n;cin>>n;row.resize(n);for(int& v:row)cin>>v;}
    for(int arm=0;arm<2;arm++){
        int n;cin>>n;
        long long counts[40]={},hist[40]={};
        for(int caseid=0;caseid<n;caseid++){
            int i,j,l,r,m;cin>>i>>j>>l>>r>>m;
            vector<Edge> e(m);for(auto& u:e)cin>>u.i>>u.j>>u.c;
            assert(m<40);
            for(int p=0;p<9;p++)for(int q=0;q<9;q++)if(p!=q){
                for(int s=0;s+l<=int(X[p].size());s++)for(int t=0;t+r<=int(X[q].size());t++){
                    int match=0;
                    for(auto u:e)match+=X[p][s+u.i]==X[q][t+u.j];
                    counts[match]++;
                    if(match<8)continue;
                    map<pair<int,int>,int> atoms;
                    for(auto u:e)if(X[p][s+u.i]==X[q][t+u.j])atoms[{u.c,X[p][s+u.i]}]++;
                    vector<Atom> v;
                    for(auto [key,num]:atoms)v.push_back({key.first,key.second,num});
                    int h=maxlinks(v);
                    hist[h]++;
                    if(h>=12)cout<<"W "<<arm<<' '<<i<<' '<<j<<' '<<p<<' '<<s<<' '<<q<<' '<<t<<' '<<h<<'\n';
                }
            }
        }
        for(int k=0;k<40;k++)if(counts[k]||hist[k])cout<<"C "<<arm<<' '<<k<<' '<<counts[k]<<' '<<hist[k]<<'\n';
    }
}
