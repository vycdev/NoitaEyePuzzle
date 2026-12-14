// Reverse cycle. Recover the inverse permutation by undoing the swaps in reverse order.
#include <array>
#include <algorithm>
#include <cassert>
#include <ctime>
#include <iostream>
#include <set>
#include <vector>
#include <cstdint>
using namespace std;
constexpr uint64_t p=2147483647;
unsigned previous_pm(unsigned x){
    return (uint64_t(x)*1407677000)%p;
}
#ifdef SPACING
#ifdef COINCIDENCE
#include "icc_reverse.h"
#else
#include "spacing_replay.h"
#endif
#endif
struct Record{
#ifdef SPACING
    Replay replay;
#endif
    vector<pair<int,int>> pad;
    int hits[82][82]{};
    bool bad[8][82][2]{};
    long long sums[11]{};
    unsigned allowed[3][82]{};
    void load(int side) {
        string w[8];
        for(auto &z:w)cin>>z;
        set<int> T[82];
        for(int panel=0;panel<9;panel++){
            int L,slot;
            cin>>L;
            vector<int> slots;
            for(int j=0;j<L;j++){
                cin>>slot;
                slots.push_back(slot);
                T[slot].insert(j);
                for(int i=0;i<8;i++)
                    bad[i][slot][w[i][j%w[i].size()]=='0']=true;
            }
#ifdef SPACING
            replay.side=side;
            replay.add(slots,panel);
#endif
            if(L%3)pad.emplace_back(L%3,slot);
        }
        sort(pad.rbegin(),pad.rend());
        for(int i=0;i<82;i++) {
            for(int j=i+1;j<82;j++){
                set<int> gap;
                for(int t:T[i])for(int u:T[j])gap.insert(abs(t-u));
                int total=0;
                for(int k=1;k<=32;k++) {
                    bool ok=true;
                    for(int v:gap) if(v%k==0){ok=false;break;}
                    total+=ok;
                }
                hits[i][j]=hits[j][i]=total;
            }
            for(int n=0;n<3;n++) {
                int z=i;
                allowed[n][i]=1;
                for(int k=0;k<n;k++){
                    if((side?z/27:z%3)!=0)allowed[n][i]=0;
                    z=side?(z*3)%81:z/3;
                }
            }
        }
    }
    inline void visit(const int* code,const int* rank){
        int extraNeed=0;
        for(auto [k,j]:pad){
            int x=code[j];
            if(x==81)extraNeed=max(extraNeed,k);
            else if(!allowed[k][x])return;
        }
#ifdef SPACING
        replay.check(code,rank,allowed[extraNeed]);
#else
        int total=0;
        int y=rank[81];
        for(int i=0;i<81;i++)total+=allowed[extraNeed][i]*hits[rank[i]][y];
        sums[10]++;
        sums[9]+=total;
        sums[8]+=total>0;
        for(int i=0;i<8;i++)sums[i]+=!bad[i][rank[0]][0]&&!bad[i][y][1];
#endif
    }
};
static Record tests[4][2][2];
static unsigned sequence[8192+81];
int main(){
#ifdef SPACING
    fill_tables();
#endif
    unsigned first;
    uint64_t size;
    cin>>first>>size;
    for(auto &a:tests)for(auto &b:a)for(int side=0;side<2;side++) b[side].load(side);
    assert(cin && uint64_t(previous_pm(1))*16807%p==1);
    // 'first' is the last draw of the last shuffle in the forward interval.
    for(uint64_t done=0;done<size;done+=8192){
        if(clock()>1600.*CLOCKS_PER_SEC)return 3;
        int n=min<uint64_t>(8192,size-done);
        for(int i=0;i<n+80;i++) {
            sequence[i]=first;
            first=previous_pm(first);
        }
        first=sequence[n];
        for(int base=0;base<n;base++){
            int undo[82],direct[82];
            for(int i=0;i<=81;i++)undo[i]=i;
            for(int i=1;i<=81;i++){
                int k=(2*uint64_t(sequence[base+i-1])*i+p)/(2*p);
                int v=undo[k];
                undo[k]=undo[i]; undo[i]=v;
            }
            for(int i=0;i<=81;i++) direct[undo[i]]=i;
            for(auto &a:tests) {
                for(auto &b:a[0])b.visit(undo,direct);
                for(auto &b:a[1])b.visit(direct,undo);
            }
        }
    }
    for(auto &a:tests)for(auto &b:a)for(auto &c:b) {
#ifdef SPACING
        c.replay.report();
#else
        for(auto x:c.sums)cout<<x<<" ";
        cout<<"\n";
#endif
    }
    cerr<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
