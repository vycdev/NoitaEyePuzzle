#include <algorithm>
#include <random>
#include <vector>
#include <cassert>
#include <cstdint>
using byte_t=unsigned char;

extern "C" int direct(uint64_t seed, const byte_t* row, const byte_t* locked,
                      int n, int masked, int strength,int B,int* out){
    std::seed_seq init{uint32_t(seed),uint32_t(seed>>32)};
    std::mt19937 rng(init);
    auto pick=[&](uint32_t lim){
        uint32_t v;
        do v=rng(); while(v<(-lim)%lim);
        return v%lim;
    };
    std::vector<int> idx;
    for(int i=0;i<n;++i) if(!locked[i]) idx.push_back(i);
    std::vector<byte_t> data(row,row+n);
    auto gap2=[&](){
        int k=0;
        for(int i=26;i<n;i++)
            if(data[i-2]==data[i] && (!masked || !(locked[i-2]||locked[i-1]||locked[i]))) ++k;
        return k;
    };
    int target=gap2(),peak=0;
    for(int t=0;t<B;t++){
        int tries=0;
        while(true){
            if(++tries>1000000) return -1;
            for(int j=0;j+1<int(idx.size());++j)
                std::swap(data[idx[j]],data[idx[j+pick(idx.size()-j)]]);
            if(std::adjacent_find(data.begin(),data.end())!=data.end() || gap2()!=target)
                continue;
            bool accept=true;
            int value=0;
            for(int i=24;i<n && accept;i++){
                if(masked && locked[i]) continue;
                for(int d=1;d<=6 && i+d<n;++d){
                    if(masked && locked[i+d]) break;
                    if(data[i]==data[i+d]){
                        if(d>=3){
                            if(strength && int(pick(80))>=80-strength*(20-3*(d-1))) accept=false;
                            value+=7-d;
                        }
                        break;
                    }
                }
            }
            if(accept){
                // Validate accepted statistics by ending position.
                int sum=0;
                for(int j=27;j<n;j++) for(int d=3;d<=6 && d<=j-24;d++){
                    if(masked && std::count(locked+j-d,locked+j+1,1)) continue;
                    if(data[j]==data[j-d] && std::find(data.begin()+j-d+1,data.begin()+j,data[j])==data.begin()+j)
                        sum+=7-d;
                }
                assert(sum==value);
                out[t]+=value;
                peak=std::max(peak,tries);
                break;
            }
        }
    }
    return peak;
}
