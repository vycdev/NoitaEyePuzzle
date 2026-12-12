#include "fast.cpp"
// Per-panel shuffles using duplicated tickets, independent of the cumulative dealer.
extern "C" int paneldeal(ull seed, const byte_t* parent, const byte_t* base,
                         const int* factor, byte_t* out){
    Random rng(seed);
    int offset=0,stuck=0;
    for(int n:L){
        std::vector<int> original[83];
        for(int i=offset;i<offset+n;i++) original[parent[base[i]]].push_back(base[i]);
        int attempt=0;
        while(true){
            if(++attempt>256) return -1;
            std::vector<int> bags[83];
            std::copy(original,original+83,bags);
            int i=0;
            for(;i<n;i++){
                auto &bag=bags[parent[base[i+offset]]];
                int total=0;
                int weights[136];
                int k=0;
                for(int x:bag){
                    int f=20;
                    for(int d=1;d<=6 && d<=i+1;d++){
                        if((d==i+1?66:out[offset+i-d])==x){
                            f=d==1?0:factor[d-2];
                            break;
                        }
                    }
                    total+=f;
                    weights[k++]=total;
                }
                if(!total) break;
                int u=rng(total);
                int ix=std::upper_bound(weights,weights+k,u)-weights;
                out[offset+i]=bag[ix];
                bag.erase(bag.begin()+ix);
            }
            if(i==n) break;
            stuck++;
        }
        offset+=n;
    }
    return stuck;
}
