// Intern entire arrays. Row caches are local to ONE complete raw sampler word.
// stdout is a stream of (id,d,lengths[],ranked bytes), never a stored dump.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <algorithm>
#include <array>
#include <cstring>
#include <ctime>
#include <string>
#include <unordered_map>
#include <vector>
#include <sys/resource.h>
#include "rows.hpp"
using namespace rows;
constexpr U P=2147483647;
constexpr int MAXD=10496;
U x[MAXD+1];
void deal(){
    U state=x[30];
    int deck[83]{};
    for(int i=0;i<30;i++) deck[i]=i;
    for(int j=29;j>=0;j--){
        state=L(state)*16807%P;
        std::swap(deck[j],deck[(j*L(state)+P/2)/P]);
    }
    assert(state==234899046);
    for(int i=0;i<83;i++) deck[i]=i;
    for(int j=82;j>=74;j--){
        state=L(state)*16807%P;
        std::swap(deck[j],deck[(j*L(state)+P/2)/P]);
    }
    int expected[]={50,80,36,76,63,34,27,77,33};
    assert(std::equal(deck+74,deck+83,expected));
}
int main(){
    clock_t t0=clock();
    x[0]=234899046;
    for(int j=1;j<=MAXD;j++) x[j]=L(x[j-1])*1407677000%P;
    for(int j=0;j<MAXD;j++) assert(L(x[j+1])*16807%P==x[j]);
    int programs;
    while(scanf("%d",&programs)==1){
        assert(clock()-t0<1500.0*CLOCKS_PER_SEC);
        assert(memory()<3900000000L);
        for(auto& t:times) t.clear();
        // Recreate every raw label. No draws are skipped in a rejected prefix.
        long long a,d;
        assert(scanf("%lld%lld",&a,&d)==2);
        for(int i=30;i<MAXD;i++){
            raw[i]=int(((164*__int128(d)+2*a)*x[i]+__int128(d-a)*P)/(2*__int128(d)*P));
            times[raw[i]].push_back(i);
        }
        std::unordered_map<int,Edge> cache;
        while(programs--){
            int id,lo,hi;
            assert(scanf("%d%d%d",&id,&lo,&hi)==3 && lo>=30 && hi<=MAXD+1);
            int k=30+id/4;
            for(int start=lo;start<hi;start++){
                U ids[31]{};
                uint16_t hdr[33]={uint16_t(id),uint16_t(start)};
                Bytes rows[31];
                int cur=start;
                for(int j=0;j<k;j++){
                    int h=std::array<int,4>{0,82,j,82-j}[id%4];
                    auto it=cache.try_emplace(cur*83+h);
                    Edge& edge=it.first->second;
                    if(it.second) edge=read(cur,h);
                    rows[j]=edge.ranks;
                    ids[j]=edge.name;
                    hdr[2+j]=cur-edge.end;
                    cur=edge.end;
                }
                assert(cur==30);
                deal();
                auto tail=intern(tails,ids+1,4*(k-1));
                L code=(L(tail)<<32)|ids[0];
                tables[code]|=1u<<id;
                separate.push_back(code);
                ++starts[id];
                assert(fwrite(hdr,2,2+k,stdout)==size_t(2+k));
                assert(fwrite(rows,82,k,stdout)==size_t(k));
            }
        }
    }
    std::sort(separate.begin(),separate.end());
    assert(size_t(std::unique(separate.begin(),separate.end())-separate.begin())==tables.size());
    for(int i=0;i<8;i++){
        L count=0;
        for(auto [code,flags]:tables) count+=(flags>>i)&1;
        fprintf(stderr,"%d %llu %llu\n",i,starts[i],count);
    }
    double dt=double(clock()-t0)/CLOCKS_PER_SEC;
    assert(dt<1500 && memory()<4000000000L);
    fprintf(stderr,"%zu %zu %zu %llu %llu %ld %.6f\n",names.size(),tails.size(),tables.size(),work,steps,memory(),dt);
}
