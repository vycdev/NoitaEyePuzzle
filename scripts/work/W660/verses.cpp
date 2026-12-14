// Pre-filter each possible tail by repeated-rank implications in isolation.
// Join the lists after checking their complete anchor context.
#include <iostream>
#include <vector>
#include <array>
#include <cassert>
#include <algorithm>
#include <set>
using namespace std;
using Row=vector<int>;
using Chart=array<unsigned char,83>;
struct Trial {int a,b,p,q,start,end;Chart seen;};
struct Option {int start;Chart seen;};
struct Tail {
    Row text;
    Row cuts;
    array<vector<Option>,9> options;
    bool ready[9]={};
    void prep(int p,const Row& x){
        if(ready[p])return;
        ready[p]=true;
        for(int mask=0;mask<(1<<cuts.size());mask++){
            Row off;int gap=0;
            for(int j=0;j<int(text.size());j++){
                for(int h=0;h<int(cuts.size());h++)if(cuts[h]==j && mask>>h&1)gap++;
                off.push_back(j+gap);
            }
            for(int s=0;s+off.back()<int(x.size());s++){
                Chart seen{};
                bool ok=true;
                for(int j=0;j<int(off.size());j++){
                    auto& z=seen[x[s+off[j]]];
                    if(z && z!=text[j]){ok=false;break;}
                    z=text[j];
                }
                if(ok)options[p].push_back({s,seen});
            }
        }
    }
};
bool conflict(const Chart& a,const Chart& b){
    for(int k=0;k<83;k++)if(a[k]&&b[k]&&a[k]!=b[k])return true;
    return false;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vector<Row> X(9);
    for(auto& row:X){int n;cin>>n;row.resize(n);for(int& v:row)cin>>v;}
    int m,n,k,r;cin>>m>>n>>k>>r;
    vector<Trial> anchors(m);
    for(auto& t:anchors){
        cin>>t.a>>t.b>>t.p>>t.q>>t.start>>t.end;
        for(auto& v:t.seen){int z;cin>>z;v=z;}
    }
    vector<Tail> lines(n);
    for(auto& l:lines){
        int count;cin>>count;
        for(int j=0;j<count;j++){
            if(j)l.cuts.push_back(l.text.size());
            int a;cin>>a;
            for(int i=0;i<a;i++){int c;cin>>c;l.text.push_back(c);}
        }
    }
    Row chosen(k);
    while(r--){
        for(int& v:chosen)cin>>v;
        long long full=0,extra=0;
        set<pair<int,int>> pairs;
        for(const auto& t:anchors){
            auto& a=lines[chosen[t.a]];auto& b=lines[chosen[t.b]];
            a.prep(t.p,X[t.p]);b.prep(t.q,X[t.q]);
            for(const auto& x:a.options[t.p]){
                if(x.start<t.start||conflict(t.seen,x.seen))continue;
                for(const auto& y:b.options[t.q]){
                    if(y.start<t.end||conflict(t.seen,y.seen)||conflict(x.seen,y.seen))continue;
                    full++;
                    for(int i=0;i<83;i++)if(!t.seen[i]&&x.seen[i]&&y.seen[i]){extra++;break;}
                    pairs.emplace(t.a,t.b);
                }
            }
        }
        cout<<full<<' '<<extra<<' '<<pairs.size()<<'\n';
    }
}
