// Second index for W751. Store the 12 coordinates of a block in two bit planes.
// For a sum mod 3 the ones are (0+1, 1+0, 2+2) and twos are symmetric.
#include <cstdint>
#include <vector>
#include <algorithm>
using namespace std;
using U = uint32_t;
using L = uint64_t;
struct Digit {
    U a,b;
    Digit plus(Digit d) const {
        U z=~(a|b), w=~(d.a|d.b);
        return {(z&d.a)|(a&w)|(b&d.b), (z&d.b)|(b&w)|(a&d.a)};
    }
    Digit neg() const { return {b,a}; }
};
static Digit pack(const uint8_t* v) {
    U a=0,b=0;
    for(int i=0;i<12;i++){
        a |= U(v[i]==1)<<i;
        b |= U(v[i]==2)<<i;
    }
    return {a,b};
}
extern "C" int pairs(const uint8_t* text, int length, const int* offsets, int size,
                    const uint8_t* tests, int depth, int width, int* output, int cap){
    vector<Digit> blocks(length/3-3);
    for(int i=0;i<int(blocks.size());i++) blocks[i]=pack(text+3*i);
    int power=1;
    while ((1<<power)<2*size) power++;
    vector<int> buckets(1<<power,-1),chain(size);
    vector<L> keys(size);
    int found=0;
    vector<vector<int>> add(depth), sub(depth);
    for(int d=0;d<depth;d++) for(int j=0;j<width;j++){
        if(tests[d*width+j]==1) add[d].push_back(4*j);
        if(tests[d*width+j]==2) sub[d].push_back(4*j);
    }
    for(int i=0;i<size;i++){
        L k=0;
        const Digit* in=blocks.data()+offsets[i];
        for(int d=0;d<depth;d++){
            Digit x{0,0};
            for(int j:add[d]) x=x.plus(in[j]);
            for(int j:sub[d]) x=x.plus(in[j].neg());
            k=(k<<24)|(x.a<<12)|x.b;
        }
        keys[i]=k;
        U h=(k*11400714819323198485ULL)>>(64-power);
        for(int j=buckets[h];j>=0;j=chain[j]) if(k==keys[j]){
            if(found>=cap) return -1;
            output[2*found]=j;
            output[2*found+1]=i;
            found++;
        }
        chain[i]=buckets[h];
        buckets[h]=i;
    }
    return found;
}
