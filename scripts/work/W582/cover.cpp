// Integer dual certificates, no ciphertext or substitution table required.
// Input consists of unbroken supported verse runs, separated by runo or holes.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
constexpr int scale=10000, alphabet=30, D=alphabet*alphabet;
using Weight=array<int,D>;
using Row=vector<int>;
using Book=vector<Row>;
using Pick=pair<int,int>;
struct Window {int score; Pick where;};
struct Group {
    int length, multiplicity;
    set<Pick> visited;
    vector<Row> active;
};
vector<Group> groups;
Book streams;
Weight freq;
void input(){
    int n;
    cin>>n;
    for(int i=0;i<n;++i){
        int size;cin>>size;
        Row row(size);
        for(int& v:row) cin>>v;
        for(int s=0;s<2;++s){
            Row pairs;
            for(int j=s;j+1<size;j+=2){
                int type=30*row[j]+row[j+1];
                assert(type>=0&&type<D);
                ++freq[type];pairs.push_back(type);
            }
            if(pairs.size()>=48) streams.push_back(move(pairs));
        }
    }
}
// Save a maximizer for each stream for inexpensive working-set optimization.
int price(Group& g,const Weight& w){
    int best=0;
    for(int k=0;k<(int)streams.size();k++){
        const Row& x=streams[k];
        if((int)x.size()<g.length) continue;
        Weight count{};
        int sum=0;
        for(int j=0;j<g.length;j++)
            if(count[x[j]]++==0) sum+=scale-w[x[j]];
        Window top={sum,{k,0}};
        for(int j=g.length;j<(int)x.size();j++){
            int old=x[j-g.length],cur=x[j];
            if(--count[old]==0) sum-=scale-w[old];
            if(count[cur]++==0) sum+=scale-w[cur];
            if(sum>top.score) top={sum,{k,j+1-g.length}};
        }
        best=max(best,top.score);
        if(g.visited.insert(top.where).second){
            auto a=x.begin()+top.where.second;
            Row r(a,a+g.length);
            sort(r.begin(),r.end());r.erase(unique(r.begin(),r.end()),r.end());
            g.active.push_back(move(r));
        }
    }
    return best;
}
Weight improve(Weight w,int outer){
    Weight avg{};
    for(int iter=0;iter<100;iter++){
        Weight updates{};
        for(const auto& g:groups){
            int best=-1;
            const Row *r=nullptr;
            for(const Row& ids:g.active){
                int val=scale*(int)ids.size();
                for(int id:ids) val-=w[id];
                if(val>best){best=val;r=&ids;}
            }
            for(int id:*r) updates[id]+=g.multiplicity;
        }
        int rate=max(2,1200/(4+outer*2+iter/8));
        for(int i=0;i<D;++i){
            w[i]=clamp(w[i]+rate*(updates[i]-1),0,scale);
            if(iter>=50) avg[i]+=w[i];
        }
    }
    for(int& v:avg) v=(v+25)/50;
    return avg;
}
void solve(int s,int rounds){
    Row lengths;
    for(int n:{97,101,116,100,135,122,117,118,112}) lengths.push_back((n-s)/2);
    groups.clear();
    for(int m:set<int>(lengths.begin(),lengths.end()))
        groups.push_back({m,(int)count(lengths.begin(),lengths.end(),m),{},{}});
    Row order(D);
    iota(order.begin(),order.end(),0);
    stable_sort(order.begin(),order.end(),[](int a,int b){return freq[a]>freq[b];});
    Weight w{},cert{};
    int record=100000000;
    Row history,peak,zero;
    auto assess=[&](Weight y){
        int obj=accumulate(y.begin(),y.end(),0);
        Row scores;
        for(auto& g:groups){
            int p=price(g,y);
            obj+=g.multiplicity*p;
            scores.push_back(p);
        }
        if(history.empty()) zero=scores;
        history.push_back(obj);
        if(obj<record) {record=obj;cert=y;peak=scores;}
    };
    assess(w);
    for(int n:{40,80,120}){
        for(int j=0;j<n;++j) w[order[j]]=scale;
        assess(w);
    }
    w=cert;
    for(int j=0;j<rounds;++j){
        w=improve(w,j);
        assess(w);
    }
    for(const Row& x:{history,zero,peak,Row(cert.begin(),cert.end())}){
        for(int a:x) cout<<a<<' ';
        cout<<'\n';
    }
    cout.flush();
}
int main(int argc,char** argv){
    ios::sync_with_stdio(false);
    input();
    for(int s=0;s<=1;s++) solve(s,stoi(argv[1]));
}
