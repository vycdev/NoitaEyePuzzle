#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
constexpr int K=83, N=160;
using Engine=mt19937_64;
struct Panel {
    int n;
    int v[N]{};
    bool free[N]{};
    vector<int> starts[7];
    int freq[K*K]{};
    int edge(int t)const{return v[t]*K+v[t+1];}
    void read(){
        cin>>n;assert(n<N);
        for(int i=0;i<n;i++)cin>>v[i];
        int m;cin>>m;
        while(m--){int t;cin>>t;free[t]=true;}
        for(int t=0;t<n;t++){
            for(int d=1;d<=6 && free[t+d-1];d++)starts[d].push_back(t);
            if(free[t] && free[t+1])freq[edge(t)]++;
        }
    }
};
int draw(Engine& g,int n){return uniform_int_distribution<int>(0,n-1)(g);}
struct Packet {
    Panel p[9];
    // One four-bit lane for each panel on each side.
    int mask[2][K*K]{};
    void read(){
        for(int i=0;i<9;i++){
            p[i].read();
            for(int e=0;e<K*K;e++)if(p[i].freq[e])mask[i%2][e]|=1<<(4*(i/2));
        }
    }
    void send()const{
        for(auto& a:p)for(int t:a.starts[1])cout<<a.v[t]<<' ';
        cout<<'\n';
    }
    int64_t opp(int i,int e){
        auto &m=mask[1-i%2];
        return m[e]+(int64_t(m[e%K*K+e/K])<<24);
    }
    bool move(int i,int a,int b,int d){
        if(a<0 || b-a<d)return false;
        Panel& r=p[i];
        int l[4],n=0;
        // Internal block edges move unchanged. Only the cuts matter.
        for(int t:{a-1,a+d-1,b-1,b+d-1})
            if(t>=0 && (!n || l[n-1]!=t))l[n++]=t;
        int old[4],fresh[4],size=0;
        for(int j=0;j<n;j++){
            int t=l[j];
            if(r.free[t] && r.free[t+1])old[size++]=r.edge(t);
        }
        auto flip=[&](){swap_ranges(r.v+a,r.v+a+d,r.v+b);};
        flip();
        int k=0;
        for(int j=0;j<n;j++){
            int t=l[j];
            if(t+1<r.n && r.v[t]==r.v[t+1]){flip();return false;}
            if(r.free[t] && r.free[t+1])fresh[k++]=r.edge(t);
        }
        assert(k==size);
        int64_t delta=0;
        for(int j=0;j<size;j++)if(!--r.freq[old[j]])delta-=opp(i,old[j]);
        for(int j=0;j<size;j++)if(!r.freq[fresh[j]]++)delta+=opp(i,fresh[j]);
        if(delta){
            for(int j=0;j<size;j++){--r.freq[fresh[j]];++r.freq[old[j]];}
            flip();return false;
        }
        int bit=1<<(4*(i/2));
        for(int j=0;j<size;j++)if(!r.freq[old[j]])mask[i%2][old[j]]&=~bit;
        for(int j=0;j<size;j++)mask[i%2][fresh[j]]|=bit;
        return true;
    }
    void walk(int steps,int audit){
        array<uint32_t,8> seed;
        for(auto& x:seed)cin>>x;
        assert(cin);
        seed_seq s(seed.begin(),seed.end());
        Engine g(s);
        int accepted=0;
        for(int k=0;k<steps;k++){
            int i=draw(g,9),d=draw(g,4)?1:2+draw(g,5);
            auto &starts=p[i].starts[d];
            int a=-1,b=-1;
            if(!starts.empty()){
                a=starts[draw(g,starts.size())];
                b=starts[draw(g,starts.size())];
                if(a>b)swap(a,b);
            }
            bool ok=move(i,a,b,d);
            accepted+=ok;
            if(k<audit)cout<<i<<' '<<a<<' '<<b<<' '<<d<<' '<<ok<<'\n';
        }
        cout<<accepted<<' ';
        send();
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Packet ancestor;
    ancestor.read();
    int n,steps,audit;cin>>n>>steps>>audit;
    ancestor.walk(steps,audit);
    while(n--){
        Packet child=ancestor;
        child.walk(steps,0);
    }
}
