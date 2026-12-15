#include "streams.hpp"
#include <unordered_map>
#include <cstring>
// Position mask of occurrences of one supplied letter.
using WordSet = array<Bits,30>;
struct Edge{U l,r;};
struct Chain {
    const Observation &z;
    int n;
    vector<Edge> edges[64][64];
    explicit Chain(const Observation &z):z(z),n(z.n){
        for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)
            for(int a=0;a<=i;a++)for(int b=a;b<=a+j-i;b++)
                if(z.x[i][a]==z.x[j][b])edges[j][i].push_back({U(a),U(b)});
    }
    int longest(Bits w){
        U length[64][64];
        int mx=0;
        for(Bits work=w;work;work&=work-1){
            int j=__builtin_ctzll(work);
            memset(length[j],0,j+1);
            for(Bits earlier=w^work;earlier;earlier&=earlier-1){
                int i=__builtin_ctzll(earlier);
                for(auto e:edges[j][i]){
                    int k=length[i][e.l]+1;
                    if(k>length[j][e.r]){
                        length[j][e.r]=k;
                        mx=max(mx,k);
                    }
                }
            }
        }
        return mx+1;
    }
};
// B enumerates possible last two equal-column visits in reverse.
// The predecessor of a state (t,a) has both counts (b, i-b)
// no larger than (a,t-a). Only chase chains that can improve best.
using State=uint16_t;
struct Parents{
    Bits clocks=0;
    vector<State> parent;
};
struct Back {
    Parents pred[4096];
    vector<State> ends[64];
    Bits can[64]{};
    explicit Back(const Observation &z){
        vector<State> col[82];
        for(int i=0;i<z.n;i++)for(int a=0;a<=i;a++)
            col[z.x[i][a]].push_back(State(64*i+a));
        for(auto &list:col)for(State u:list){
            int j=u>>6,b=u&63;
            auto &state=pred[u];
            for(State v:list){
                int i=v>>6,a=v&63;
                if(i<j && a<=b && i-a<=j-b){
                    state.clocks|=bit(i);
                    state.parent.push_back(v);
                }
            }
            if(state.clocks){
                can[j]|=state.clocks;
                ends[j].push_back(u);
            }
        }
    }
    int best;
    void walk(State u,Bits w,int length){
        const auto &s=pred[u];
        if(!(s.clocks&w))return;
        best=max(best,length+1);
        for(auto v:s.parent)if((w&bit(v>>6)) && (pred[v].clocks&w))
            walk(v,w,length+1);
    }
    int longest(Bits w){
        best=1;
        for(Bits rem=w;rem;){
            int t=63-__builtin_clzll(rem);
            if(__builtin_popcountll(rem)<=best) break;
            rem^=bit(t);
            if(can[t]&rem)for(auto u:ends[t])if(pred[u].clocks&rem)walk(u,rem,1);
        }
        return best;
    }
};
template<class Rule>
void score(Rule &rule, const vector<WordSet>&source, int n,ofstream &log,Timer tm){
    unordered_map<Bits,int> memo;
    array<int,65> hist{};
    int idx=0;
    for(const auto &row:source){
        int cost=n;
        for(Bits w:row)if(w){
            if(!(w&(w-1))){--cost;continue;}
            auto [entry,fresh]=memo.try_emplace(w,0);
            if(fresh)entry->second=rule.longest(w);
            cost-=entry->second;
        }
        assert(cost>=0 && cost<=n);
        log.put(char(cost));hist[cost]++;
        if((++idx&2047)==0)tm.check();
    }
    for(int i=0;i<=n;++i)cout<<' '<<hist[i];
    cout<<' '<<memo.size()<<' '<<seconds()<<endl;
}
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==3);
    Timer tm{300};
    bool alt=string(argv[1])=="B";
    ofstream log(argv[2],ios::binary);
    int size,num,ncells,n;
    map<I,Stream> streams;
    while(cin>>size>>num>>ncells>>n){
        Text book(size);
        for(auto &c:book){int v;cin>>v;c=v;}
        vector<WordSet> source(num);
        for(auto &w:source){
            int i;cin>>i;w.fill(0);
            for(int t=0;t<n;t++)w[book[i+t]]|=bit(t);
        }
        while(ncells--){
            string tag;int stop,dir;
            cin>>tag>>stop>>dir;
            Text y(n);
            for(auto &c:y){int v;cin>>v;c=v;}
            assert(cin);
            streams.try_emplace(stop,alt,stop,64);
            Observation z(streams.at(stop),dir,y);
            cout<<tag;
            if(alt){Back b(z);score(b,source,n,log,tm);}
            else {Chain a(z);score(a,source,n,log,tm);}
        }
    }
    assert(cin.eof()&&log);
}
