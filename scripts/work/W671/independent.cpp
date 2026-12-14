// Exhaustive independent check. Read 40 lines of nine labels (slot 74..82).
// Walk seeds themselves, move cards, count through a trie of dealt labels.
// Continue outside the trie whenever all labels so far belong to the c0 set.
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
struct Node {
    int child[83]{};
    uint64_t count=0;
};
constexpr uint64_t p=2147483647;
int main() {
    auto t0=chrono::steady_clock::now();
    vector<Node> nodes(1);
    array<array<int,9>,40> paths;
    array<bool,83> member{};
    for(int k=0;k<40;++k) {
        int labels[9], v=0;
        for(auto &x:labels) {
            cin>>x; assert(cin && x>=0 && x<83);
            if(!k) member[x]=true;
        }
        for(int i=8;i>=0;--i) {
            int x=labels[i];
            if(!nodes[v].child[x]){
                nodes[v].child[x]=nodes.size(); nodes.emplace_back();
            }
            v=nodes[v].child[x];
            paths[k][8-i]=v;
        }
    }
    array<int,83> d;
    iota(d.begin(),d.end(),0);
    uint64_t cnt[9]={};
    for(uint32_t seed=1;seed<p;seed++){
        uint64_t s=seed;
        int pos[9], n=0,v=0;
        bool inSet=true;
        for(int i=82;i>=74;--i) {
            s=s*16807%p;
            // Rational nearest via doubled numerator, avoiding an additive bias.
            int j=((2*i*s)/p+1)/2;
            int x=d[j];
            inSet &= member[x];
            if(inSet) ++cnt[n];
            if(v>=0) {
                int next=nodes[v].child[x];
                if(next) { v=next; ++nodes[v].count; }
                else v=-1;
            }
            if(!inSet && v<0) break;
            pos[n++]=j;
            swap(d[j],d[i]);
        }
        if(n==9){
            cout<<"hit "<<seed<<' '<<inSet;
            for(int i=74;i<=82;i++)cout<<' '<<d[i];
            cout<<'\n';
        }
        while(n>0) { --n; swap(d[82-n],d[pos[n]]); }
    }
    for(auto &path:paths) {
        cout<<"row";
        for(auto v:path) cout<<' '<<nodes[v].count;
        cout<<'\n';
    }
    cout<<"subset";for(auto x:cnt)cout<<' '<<x;
    cout<<"\nseconds "<<chrono::duration<double>(chrono::steady_clock::now()-t0).count()<<'\n';
}
