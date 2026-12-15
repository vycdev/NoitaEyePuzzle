// New necessary binary restrictions between indices in the same part.
#include <map>
struct PairRules {
    struct Link {int v; U delta;};
    vector<Link> binary[N];
    map<pair<int,int>,U> masks;
    U roll(U s,int k,int m) const {return ((s<<k)|(s>>(m-k)))&((1u<<m)-1);}
    void add(const vector<Triple>& edges,int m,bool check){
        U full=(1u<<m)-1;
        for(int p=0;p<3;p++){
            map<pair<int,int>,vector<pair<int,U>>> buckets;
            for(auto e:edges){
                int i=e.a[p];
                auto& row=buckets[{e.a[(p+1)%3],e.a[(p+2)%3]}];
                for(auto [j,s]:row){
                    // directed constraint: value at j minus value at i
                    U delta=0,neg=0;
                    if(!check){
                        for(U v=e.mask;v;v&=v-1)delta|=roll(s,m-low(v),m);
                        if(delta==full)continue;
                        for(U v=delta;v;v&=v-1)neg|=1u<<((m-low(v))%m);
                    }else{
                        for(int x=0;x<m;x++)if(e.mask&(1u<<x))
                            for(int y=0;y<m;y++)if(s&(1u<<y)){
                                delta|=1u<<((m+y-x)%m);
                                neg|=1u<<((m+x-y)%m);
                            }
                        if(delta==full)continue;
                    }
                    masks.try_emplace({i,j},full).first->second&=delta;
                    masks.try_emplace({j,i},full).first->second&=neg;
                }
                row.emplace_back(i,e.mask);
            }
        }
        for(auto& [key,mask]:masks)binary[key.first].push_back({key.second,mask});
    }
};
