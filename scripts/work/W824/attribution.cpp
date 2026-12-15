// Practice-only replay, independent of W802's shuffle composition and counts.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <vector>
using namespace std;
using Byte = uint8_t;
using Deck = array<Byte,83>;
using Rows = array<array<Byte,48>,9>;
struct Observation {
    int t, actual, inferred;
};
struct Packet {
    Byte cell;
    Deck initial;
    array<Byte,30> slot, left, right;
    Rows letters;
};
static_assert(sizeof(Packet)==606);

array<int32_t,4> count(const Packet& p, uint64_t s) {
    array<Deck,9> real, approx;
    Deck init=p.initial;
    if(p.cell%2) swap(init[0],*find(init.begin(),init.end(),5));
    real.fill(init);
    approx.fill(init);
    Rows emitted{};
    vector<Observation> old;
    old.reserve(432);
    int exact=0,same=0,all=0,den=0;
    for(int t=0;t<48;t++){
        int earlier=int(old.size());
        for(int i=0;i<9;i++){
            int r=p.slot[p.letters[i][t]];
            int g=emitted[i][t]=real[i][r];
            int x=int(find(approx[i].begin(),approx[i].end(),g)-approx[i].begin());
            assert(r>=1 && r<=82 && x>=1 && x<=82);
            swap(real[i][r],real[i][0]);
            swap(approx[i][x],approx[i][0]);
            bool first=true;
            for(int j=0;j<i;j++){
                bool eq=emitted[i]==emitted[j]; // suffixes still zero-filled
                assert(eq==equal(p.letters[i].begin(),p.letters[i].begin()+t+1,p.letters[j].begin()));
                if(eq) first=false;
            }
            if(!first) continue;
            den+=earlier;
            for(int j=0;j<earlier;j++){
                const auto& a=old[j];
                if(a.inferred!=x) continue;
                all++;
                if(a.actual==r){
                    same++;
                    exact+=x==r;
                }
            }
            old.push_back({t,r,x});
        }
        if(t==47) break;
        // Apply each of the 81 individual exchanges directly to both decks.
        int partner[83];
        for(int i=82;i>=2;i--){
            constexpr uint64_t m=2147483647;
            s=(16807*s)%m;
            partner[i]=1+int((2*(i-1)*s+m)/(2*m));
        }
        for(int i=0;i<9;i++){
            for(int j=82;j>=2;j--){
                int k=(p.cell&2)?84-j:j;
                swap(real[i][k],real[i][partner[k]]);
                swap(approx[i][k],approx[i][partner[k]]);
            }
            int a=p.letters[i][t];
            swap(real[i][p.left[a]],real[i][p.right[a]]);
        }
    }
    assert(exact<=same && same<=all && all<=den);
    return {exact,same,all,den};
}

int main(){
    Packet p;
    array<uint32_t,32> phases;
    while(fread(&p,1,sizeof(p),stdin)==sizeof(p)){
        if(fread(&phases,1,sizeof(phases),stdin)!=sizeof(phases)) return 1;
        for(auto s:phases){
            auto v=count(p,s);
            if(fwrite(v.data(),4,4,stdout)!=4) return 2;
        }
        fflush(stdout);
    }
}
