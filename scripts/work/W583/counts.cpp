#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <random>
#include <stdexcept>
#include <vector>
using namespace std;

using Engine=mt19937_64;
struct Panel {
    vector<int> freeSites,starts,v;
    void read() {
        int n,k;
        cin>>n;
        v.resize(n);
        for(int& x:v)cin>>x;
        cin>>k;
        freeSites.resize(k);
        for(int& x:freeSites)cin>>x;
        for(int x:freeSites)if(binary_search(freeSites.begin(),freeSites.end(),x+1))starts.push_back(x);
    }
    void draw(Engine& rng) {
        for(int a=0;a<100000;a++){
            for(size_t k=freeSites.size();k>1;--k){
                auto j=uniform_int_distribution<size_t>(0,k-1)(rng);
                swap(v[freeSites[k-1]],v[freeSites[j]]);
            }
            if(adjacent_find(v.begin(),v.end())==v.end())return;
        }
        throw runtime_error("body cap");
    }
    void send() const {for(int x:v)cout<<x<<' ';}
};

pair<int,int> matches(const Panel& e,const Panel& w){
    static array<uint64_t,83*83> east{},west{};
    static uint64_t epoch=0;
    ++epoch;
    int r=0,f=0;
    for(int i:e.starts)east[83*e.v[i]+e.v[i+1]]=epoch;
    for(int i:w.starts){
        int x=w.v[i],y=w.v[i+1],k=83*x+y;
        if(west[k]==epoch)continue;
        west[k]=epoch;
        f+=east[k]==epoch;
        r+=east[83*y+x]==epoch;
    }
    return {r,f};
}

int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    array<Panel,9> p;
    for(auto& x:p)x.read();
    int n;
    cin>>n;
    for(int i=0;i<n;++i){
        array<uint32_t,8> seed;
        for(auto& x:seed)cin>>x;
        if(!cin)throw runtime_error("seed");
        seed_seq s(seed.begin(),seed.end());
        Engine rng(s);
        auto q=p;
        for(int j=0;j<8;j+=2){
            auto goal=matches(p[j],p[j+1]);
            int a=0;
            do{
                if(++a>100000)throw runtime_error("pair cap");
                q[j].draw(rng);
                q[j+1].draw(rng);
            }while(matches(q[j],q[j+1])!=goal);
            cout<<a<<' ';
        }
        q[8].draw(rng);
        for(auto& x:q)x.send();
        cout<<'\n';
    }
}
