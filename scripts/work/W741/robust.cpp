#define WINDOW_LIBRARY
#include "windows.cpp"
#include <map>
// Only the ordered sequence of B^{-1} values is relevant. Canonicalizing
// glyph names to these positions permits exact reuse, never approximate reuse.
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    map<Panel,bool> cache;
    int k,n,N;
    Panel id(83);iota(id.begin(),id.end(),0);
    while(cin>>k>>n>>N){
        Forward a;Reverse b;
        Panel B(83),ip(83);
        for(int i=0;i<83;i++){cin>>B[i];ip[B[i]]=i;}
        Packet windows(n),subsets(N);
        for(auto *set:{&windows,&subsets})for(auto &u:*set){
            int m;cin>>m;u.resize(m);for(int &x:u)cin>>x;
        }
        int hits=0,misses=0,confirmed=0,base=0,status=0;
        auto possible=[&](const Panel &row,const Panel &positions){
            Panel q=row;
            for(int &x:q)x=positions[x];
            auto it=cache.find(q);
            if(it!=cache.end()){hits++;return it->second;}
            misses++;
            bool yes=a.longest(id,q)==int(q.size());
            bool replay=b.accepts(id,q);
            assert(yes==replay);
            cache.emplace(q,yes);
            return yes;
        };
        try{
            assert(!possible(windows.front(),ip));base++;
            for(const auto &key:subsets){
                Mask moved=0;for(int x:key)moved|=bit(x);
                Panel order(n),counts(n);iota(order.begin(),order.end(),0);
                for(int i=0;i<n;i++){
                    for(int x:windows[i])counts[i]+=bool(moved&bit(x));
                    assert(counts[i]);
                }
                stable_sort(order.begin(),order.end(),[&](int i,int j){return counts[i]<counts[j];});
                auto perm=key;
                do{
                    bool ok=true;
                    auto p=ip;
                    for(int i=0;i<int(key.size());i++){
                        if(perm[i]==key[i]){ok=false;break;}
                        p[key[i]]=ip[perm[i]];
                    }
                    if(!ok)continue;
                    bool failed=false;
                    for(int i:order)if(!possible(windows[i],p)){failed=true;break;}
                    if(!failed){status=1;break;}
                    confirmed++;
                }while(next_permutation(perm.begin(),perm.end()));
                if(status)break;
            }
        }catch(Cap&){status=-1;}
        cout<<"["<<k<<","<<status<<","<<confirmed<<","<<hits<<","<<misses
            <<","<<a.nodes<<","<<b.nodes<<","<<a.probes<<","<<b.probes<<","<<base<<"]"<<endl;
    }
}
