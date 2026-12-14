// Unrelated reset tapes. Build edges only for coincident tape and clock.
#include "expansion.hpp"
#include <unordered_set>

struct Key {
    size_t operator()(Bits x) const {
        return U(x)*0x9e3779b97f4a7c15ULL ^ U(x>>64)*0xa24baed4963ee407ULL;
    }
};
using Layer=unordered_set<Bits,Key>;

template<bool Verify>
Graph build(const Rows& packet,const List& ids){
    Graph g{};
    if constexpr(Verify){
        for(int i=0;i<int(ids.size());i++)
            for(int j=0;j<int(ids.size());j++) if(ids[i]==ids[j]){
                int m=min(packet[i].size(),packet[j].size());
                for(int t=0;t<m;t++){
                    int x=packet[i][t],y=packet[j][t];
                    g.closed[x]|=bit(y);
                    g.live|=bit(x);
                }
            }
    }else{
        Bits simultaneous[3][192]{};
        for(int j=0;j<int(ids.size());j++)
            for(int t=0;t<int(packet[j].size());t++) simultaneous[ids[j]][t]|=bit(packet[j][t]);
        for(auto &tape:simultaneous) for(auto z:tape){
            g.live|=z;
            for(Bits v=z;v;v&=v-1) g.closed[first(v)]|=z;
        }
    }
    return g;
}

// Track finish prefixes. Stop when too many, never credit a prefix cap.
template<bool Verify>
int chain(const Graph& g,int a){
    Layer current{0},next;
    for(int k=1;k<=min(16,weight(g.live));k++){
        next.clear();
        for(Bits s:current){
            Bits acc=Verify ? g.live : 0;
            for(Bits v=s;v;v&=v-1){
                if constexpr(Verify) acc&=~g.closed[first(v)];
                else acc|=g.closed[first(v)];
            }
            for(Bits f=g.live^s;f;f&=f-1){
                int y=first(f);
                if constexpr(Verify){
                    if(weight(acc & ~g.closed[y])<weight(g.live)-a-k+1) continue;
                }else if(weight(acc|g.closed[y])>=a+k) continue;
                next.insert(s|bit(y));
                if(next.size()>200000) return -1;
            }
        }
        if(next.empty()) return 1000+k;
        current.swap(next);
    }
    return 0;
}

template<bool Verify>
int prove(const Graph& g,int a){
    // Cheap bound before the larger neighborhoods.
    int kind=0;
    if(exclude<Verify>(g,a,kind)) return kind;
    auto live=g.live;
    for(int r=0;r<=10;r++){
        int n=weight(live);
        if(n<=a) break;
        Bits data[82];
        int i=0,lo=100,bad=-1;
        for(Bits v=live;v;v&=v-1){
            int x=first(v);
            Bits z=g.closed[x]&live;
            if(weight(z)<lo){ lo=weight(z); bad=x; }
            data[i++]=Verify ? live^z : z;
        }
        if(r==2 || r==6 || r==10){
            // Start with the smallest neighborhoods to find counterexamples quickly.
            sort(data,data+n,[](Bits x,Bits y){
                return Verify ? weight(x)>weight(y) : weight(x)<weight(y);
            });
            for(int k:{9,11,12,10,8,7}){
                if(k>n-a) continue;
                bool fail;
                if constexpr(Verify) fail=biclique(data,n,k,n-a-k+1,live);
                else fail=small(data,n,k,0,a+k);
                if(!fail) return 100+20*r+k;
            }
        }
        live^=bit(bad);
    }
    return chain<Verify>(g,a);
}

template<bool Verify>
void run(){
    int jobs; double limit;
    cin>>jobs>>limit;
    int total=0;
    for(int j=0;j<jobs;++j){
        int n,tests,control;
        cin>>n>>tests>>control;
        Rows packet=read_rows(n);
        for(int i=0;i<tests;i++){
            int cap; cin>>cap;
            List ids(n);
            for(int &v:ids){cin>>v; assert(v>=0 && v<3);}
            if(control==3){
                Graph g=build<Verify>(packet,ids);
                Bits left=g.live,border=0;
                for(int z=weight(left);z;z--){
                    int r,expected;
                    cin>>r>>expected;
                    assert(left&bit(r));
                    left^=bit(r);
                    border=(border|g.closed[r])&left;
                    assert(weight(border)==expected && expected<cap);
                }
                cout<<0<<' ';
                continue;
            }
            int result=-2;
            if(double(clock())/CLOCKS_PER_SEC<limit){
                auto g=build<Verify>(packet,ids);
                result=prove<Verify>(g,cap);
                if(control==1){
                    int second=chain<Verify>(g,cap);
                    assert(!(result>0 && second==0));
                    result=second;
                }
                ++total;
            }
            cout<<result<<' ';
        }
        cout<<endl;
        if(!control && j%12==11) cerr<<"groups "<<Verify<<" "<<total<<" cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<endl;
}

int main(int argc,char **argv){
    ios::sync_with_stdio(false);
    assert(argc==2);
    if(string(argv[1])=="primary") run<false>(); else run<true>();
}
