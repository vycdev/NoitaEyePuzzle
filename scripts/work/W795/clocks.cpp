// W795 route B. Keep clocks as variables. Build allowed ranks by forward emission.
#include <algorithm>
#include <bitset>
#include <cassert>
#include <ctime>
#include <iostream>
#include <map>
#include <set>
#include <vector>
#include <string>
using namespace std;
namespace {
using Mask=bitset<96>;
struct Boundary {
    int a,b;
    bool operator<(const Boundary& v)const{return a*v.b < b*v.a;}
};
struct Link {
    int row,t;
    vector<Mask> draws;
};
struct Stop{};
struct Instance{
    int n,k,T;
    char sampler;
    double limit;
    clock_t base;
    vector<int> book;
    map<pair<int,int>,set<int>> facts;
    vector<Link> links;
    vector<vector<int>> adjacent;
    vector<Mask> answer;
    int bad=-1,tick=-1,smallest=999,deep=0;
    long long changes=0,tries=0,nodes=0;
    double elapsed()const{return double(clock()-base)/CLOCKS_PER_SEC;}
    bool recurse(vector<Mask> d,int depth,int seed){
        deep=max(depth,deep); nodes++;
        if((nodes&63)==1 && elapsed()>limit)throw Stop{};
        vector<int> todo;
        vector<bool> queued(links.size(),false);
        auto add=[&](int i){
            for(int j:adjacent[i])if(!queued[j]){todo.push_back(j);queued[j]=true;}
        };
        if(seed<0){for(int i=0;i<k;i++)add(i);}
        else add(seed);
        while(!todo.empty()){
            int pos=todo.back();todo.pop_back();
            const auto& e=links[pos];
            Mask& rows=d[e.row]; Mask& clocks=d[k+e.t];
            Mask nextR,nextT;
            for(int j=0;j<n;j++)if(rows[j] && (e.draws[j]&clocks).any()){
                nextR.set(j); nextT|=e.draws[j];
            }
            if(nextR.none()){
                if(bad<0){bad=e.row;tick=e.t;}
                return false;
            }
            if(nextR!=rows){changes+=rows.count()-nextR.count(); rows=nextR;add(e.row);}
            nextT&=clocks;
            if(nextT!=clocks){changes+=clocks.count()-nextT.count(); clocks=nextT;add(k+e.t);}
            queued[pos]=false;
        }
        // Value order differs from A. At a row singleton the remaining clock intervals are exact.
        int r=-1;
        for(int j=k-1;j>=0;j--)if(d[j].count()>1){
            if(r<0 || d[j].count()<d[r].count() ||
                (d[j].count()==d[r].count() && adjacent[j].size()>adjacent[r].size()))r=j;
        }
        if(r<0){answer=std::move(d);return true;}
        Mask opts=d[r];
        for(int a=n-1;a>=0;a--)if(opts[a]){
            d[r].reset();d[r].set(a);tries++;
            if(recurse(d,depth+1,r))return true;
        }
        return false;
    }
    string solve(){
        map<int,int> freq;
        for(int c:book)freq[c]++;
        // Every possible ordinal is constant from a cut (inclusive) to the next (exclusive).
        set<Boundary> points{{0,1}};
        for(auto [c,m]:freq)for(int j=1;j<m;j++)
            points.insert(sampler=='F' ? Boundary{j,m} : Boundary{2*j-1,2*m-2});
        assert(points.size()<=96);
        vector<vector<Mask>> gets(n,vector<Mask>(n));
        for(int start=0;start<n;start++){
            vector<int> rotated=book;
            rotate(rotated.begin(),rotated.begin()+start,rotated.end());
            map<int,vector<int>> lists;
            for(int y=0;y<n;y++) lists[rotated[y]].push_back(y);
            int i=0;
            for(auto [a,b]:points){
                for(auto& kv:lists){
                    auto& ranks=kv.second;
                    int m=int(ranks.size());
                    int j=sampler=='R' ? (2*a*(m-1)+b)/(2*b) : a*m/b;
                    gets[start][ranks.at(j)].set(i);
                }
                i++;
            }
        }
        Mask all;
        for(int i=0;i<int(points.size());i++)all.set(i);
        vector<Mask> d(k+T,all);
        adjacent.resize(k+T);
        for(int g=0;g<k;g++){
            d[g].reset();
            for(int a=0;a<n;a++)d[g].set(a);
        }
        for(const auto& item:facts){
            auto [g,t]=item.first;
            vector<Mask> allowed(n,all);
            for(int y:item.second)for(int j=0;j<n;j++)allowed[j]&=gets[j][y];
            for(int j=0;j<n;j++)if(allowed[j].none())d[g].reset(j);
            if(d[g].none()){bad=g;tick=t;smallest=0;return "row";}
            adjacent[g].push_back(int(links.size()));
            adjacent[k+t].push_back(int(links.size()));
            links.push_back({g,t,std::move(allowed)});
        }
        for(int i=0;i<k;i++)smallest=min(smallest,int(d[i].count()));
#ifdef CHANNEL
        // Additional redundant links for rows meeting more than once.
        // Each stored support is a turn of the second row in place of a clock interval.
        std::map<std::pair<int,int>,std::vector<std::pair<int,int>>> meetings;
        for(int t=0;t<T;t++){
            for(int u:adjacent[k+t])for(int v:adjacent[k+t])if(u<v)
                meetings[{links[u].row,links[v].row}].push_back({u,v});
        }
        for(const auto& item:meetings)if(item.second.size()>=2){
            auto [g,h]=item.first;
            vector<Mask> valid(n,d[h]);
            for(auto [u,v]:item.second){
                vector<Mask> group(points.size());
                for(int j=0;j<n;j++){
                    for(int i=0;i<int(points.size());i++)if(links[v].draws[j][i])group[i].set(j);
                }
                for(int a=0;a<n;a++){
                    Mask supported;
                    for(int i=0;i<int(points.size());i++)if(links[u].draws[a][i])supported|=group[i];
                    valid[a]&=supported;
                }
            }
            adjacent[g].push_back(links.size());
            adjacent[h].push_back(links.size());
            links.push_back({g,h-k,std::move(valid)});
        }
#endif
        if(recurse(std::move(d),0,-1))return "yes";
        return tries ? "branch" : "clock";
    }
};
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    while(true){
        Instance z;int m;
        if(!(cin>>z.n>>z.k>>z.T>>m>>z.sampler>>z.limit))return 0;
        z.base=clock();
        z.book.resize(z.n);
        for(auto& b:z.book)cin>>b;
        for(int i=0;i<m;i++){int g,t,y;cin>>g>>y>>t;z.facts[{g,t}].insert(y);}
        string code;
        try{code=z.solve();}catch(Stop&){code="cap";}
        cout<<code<<" "<<z.bad<<" -1 "<<z.tick<<" "<<z.smallest<<" "<<z.changes<<" "<<z.tries<<" "<<z.nodes<<" "<<z.deep<<" "<<z.elapsed();
        if(code=="yes")for(int i=0;i<z.k;i++)for(int j=0;j<z.n;j++)if(z.answer[i][j])cout<<" "<<j;
        cout<<endl;
    }
}
