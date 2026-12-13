// Uniform permutation conditional on a prescribed set of single-copy adjacencies.
#include <algorithm>
#include <array>
#include <iostream>
#include <random>
#include <vector>
#include <cassert>
#include <cstdint>
using namespace std;
using Engine=mt19937_64;
constexpr int K=83, N=160;
int edge(int a,int b){return min(a,b)*K+max(a,b);}
struct Panel {
    int m,n;
    array<int,N> v{},pos{},label{},next{},blocks{},in{},out{};
    array<vector<int>,K> ids;
    vector<pair<int,int>> req;
    array<int,K*K> kind{}; // -1 forbidden, 1 required
    array<int,K*K> seen{};
    vector<uint64_t> cdf;
    int attempts=0,stamp=0;
    void read(bool directed){
        cin>>m;
        for(int i=0;i<m;i++)cin>>v[i];
        cin>>n;
        for(int i=0;i<n;i++){
            cin>>pos[i];label[i]=v[pos[i]];ids[label[i]].push_back(i);
        }
        int f,k;
        cin>>f;
        while(f--){cin>>k;kind[k]=-1;}
        int h;cin>>h;
        for(int i=0;i<h;i++){
            int a,b;cin>>a>>b;
            kind[edge(a,b)]=1;
            req.emplace_back(a,b);
        }
        assert(h<12 && n<N && m<N && cin);
        uint64_t sum=0;
        for(int mask=0;mask<(directed?1:1<<h);mask++){
            array<int,K> availin{},availout{};
            for(int i=0;i<K;i++)availin[i]=availout[i]=ids[i].size();
            uint64_t w=1;
            for(int j=0;j<h;j++){
                auto [a,b]=req[j];
                if(mask>>j&1)swap(a,b);
                if(!availout[a] || !availin[b]){w=0;break;}
                w*=availout[a]-- * availin[b]--;
            }
            sum+=w;cdf.push_back(sum);
        }
        assert(sum);
    }
    int select(int a,array<int,N>& used,Engine& gen){
        auto &pool=ids[a];
        int i;
        do i=pool[uniform_int_distribution<int>(0,pool.size()-1)(gen)];while(used[i]==stamp);
        used[i]=stamp;
        return i;
    }
    bool sample(Engine& gen,const Panel *other){
        if(++attempts>1000000)throw runtime_error("proposal cap");
        stamp++;
        auto r=uniform_int_distribution<uint64_t>(0,cdf.back()-1)(gen);
        int mask=upper_bound(cdf.begin(),cdf.end(),r)-cdf.begin();
        for(int j=0;j<(int)req.size();j++){
            auto [a,b]=req[j];if(mask>>j&1)swap(a,b);
            int i=select(a,out,gen);
            next[i]=select(b,in,gen);
        }
        int size=0;
        for(int i=0;i<n;i++)if(in[i]!=stamp)blocks[size++]=i;
        shuffle(blocks.begin(),blocks.begin()+size,gen);
        int t=0;
        for(int k=0;k<size;k++){
            for(int i=blocks[k];;i=next[i]){
                int x=label[i],u=pos[t];
                if(u && v[u-1]==x)return false;
                if(t && pos[t-1]+1==u){
                    int e=edge(x,v[u-1]);
                    if(kind[e]<0 || (kind[e] && seen[e]==stamp))return false;
                    if(!kind[e] && other && other->seen[e]==other->stamp)return false;
                    seen[e]=stamp;
                }
                v[u]=x;
                t++;
                bool seam=t==n || pos[t]!=u+1;
                if(seam && u+1<m && x==v[u+1])return false;
                if(out[i]!=stamp)break;
                if(seam)return false;
            }
        }
        return t==n; // catches cycles
    }
    void send(){
        cout<<attempts<<' ';
        for(int i=0;i<n;i++)cout<<v[pos[i]]<<' ';
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int d,n;
    while(cin>>d>>n){
        Panel a,b;
        a.read(d);b.read(d);
        for(int k=0;k<n;k++){
            array<uint32_t,8> seed;
            for(auto& x:seed)cin>>x;
            assert(cin);
            seed_seq s(seed.begin(),seed.end());
            Engine gen(s);
            a.attempts=b.attempts=0;
            int both=0;
            do {
                while(!a.sample(gen,nullptr)){}
                while(!b.sample(gen,nullptr)){}
                both++;
                bool ok=true;
                for(int i=1;i<b.n;i++)if(b.pos[i]==b.pos[i-1]+1){
                    int e=edge(b.v[b.pos[i]],b.v[b.pos[i-1]]);
                    if(a.seen[e]==a.stamp && !b.kind[e]){ok=false;break;}
                }
                if(ok)break;
            }while(true);
            cout<<both<<' ';a.send();b.send();cout<<'\n';
        }
    }
}
