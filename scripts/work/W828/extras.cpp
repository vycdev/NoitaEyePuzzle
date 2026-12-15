// Count off-chart occurrences with arbitrary histories. Each branch of the
// raw prefix tree carries the number of copies of its next event.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using Count=array<int,82>;
struct Vertex{map<int,int> child;int copies=0;};
struct Edge{Count freq{};vector<int> next;};
struct Cap{};
struct Solver {
    int n,capacity,best;
    unsigned branches=0;
    double end;
    vector<Vertex> tree;
    map<int,vector<Edge>> cache;
    int fork(int j) const {
        while(tree[j].child.size()==1)j=tree[j].child.begin()->second;
        return j;
    }
    void read(int j,int b,Edge &e) {
        for(auto [v,k]:tree[j].child) {
            if(v==b){
                int f=fork(k);
                if(tree[f].child.size())e.next.push_back(f);
            } else {
                e.freq[(n+v-b)%n]+=tree[k].copies;
                read(k,b,e);
            }
        }
    }
    const vector<Edge> &choices(int j) {
        auto [p,fresh]=cache.try_emplace(j);
        if(fresh){
            for(int b=n-1;b>=0;--b){
                Edge e;
                read(j,b,e);
                p->second.push_back(e);
            }
        }
        return p->second;
    }
    int price(Count counts)const {
        // Select the smallest n-1-capacity counts.
        int h=n-1-capacity;
        if(!h)return 0;
        nth_element(counts.begin()+1,counts.begin()+1+h,counts.begin()+n);
        int cost=0;
        for(int j=1;j<=h;j++)cost+=counts[j];
        return cost;
    }
    void recurse(vector<int> active,const Count &counts) {
        if(active.empty()) {best=min(best,price(counts));return;}
        int v=active.back();
        active.pop_back();
        for(const auto &e:choices(v)){
            if(branches>=2000000 || (branches%2048==0 && double(clock())/CLOCKS_PER_SEC>=end))
                throw Cap{};
            ++branches;
            Count more=counts;
            for(int i=1;i<n;i++)more[i]+=e.freq[i];
            if(price(more)>=best)continue;
            vector<int> tail=active;
            tail.insert(tail.end(),e.next.begin(),e.next.end());
            recurse(tail,more);
            if(!best)return;
        }
    }
    void input(int panels){
        tree.emplace_back();
        for(int i=0;i<panels;i++){
            int length,j=0;
            cin>>length;
            for(int t=0;t<length;t++){
                int v;cin>>v;assert(0<=v&&v<n);
                if(!tree[j].child.count(v)){
                    tree[j].child[v]=tree.size();
                    tree.emplace_back();
                }
                j=tree[j].child.at(v);
                tree[j].copies++;
            }
        }
    }
    int solve(){
        int v=fork(0);
        if(!tree[v].child.size())return 0;
        best=100000;
        try{recurse({v},{});} catch(Cap&){return -1;}
        return best;
    }
};
int main(int argc,char **argv){
    assert(argc==2);
    int n,p,k;
    while(cin>>n>>p>>k) {
        Solver s{};
        s.end=stod(argv[1]);s.n=n;s.capacity=k;
        s.input(p);
        int result=s.solve();
        cout<<result<<" "<<s.branches<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
    }
}
