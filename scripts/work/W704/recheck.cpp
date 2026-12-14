// Second implementation. Work in card names, merging sorted visit lists.
// Replay emits aggregate histograms only. stdin contains the CSV reconstruction.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <numeric>
using namespace std;

using Row = vector<int>;
const int p = 2147483647;
int advance_pm(int s) {
    long a = 16807L*(s%127773)-2836L*(s/127773);
    return int(a>0?a:a+p);
}
int nearest(int n,int s) {
    long z = (n-1)*long(s);
    return int(z/p + (2*(z%p)>p));
}
struct Event {int panel, prior, card;};
struct Record {
    array<int,84> eligible{};
    array<int,1100> faults{};
    array<int,83> incidence{};
    void output() {
        for(auto v:eligible) cout<<v<<" ";
        for(auto v:faults) cout<<v<<" ";
        cout<<count(incidence.begin(),incidence.end(),0)<<"\n";
    }
};
struct Check {
    vector<Event> events;
    array<Row,83> at;
    array<int,83> pos;
    int state;
    Record rec[4];
    Row group;

    Check(vector<Row> const& wire,int c,int stop) {
        iota(pos.begin(),pos.end(),0);
        state=234899046;
        for(int i=82;i>=83-stop;--i) {
            state=advance_pm(state);
            int k=nearest(i+1,state);
            // Maintain original-card -> current position directly.
            for(auto& slot:pos) {
                if(slot==i) slot=k;
                else if(slot==k) slot=i;
            }
        }
        for(int row=0;row<9;++row) {
            assert(pos[wire[row][0]]==74+row);
            int last=(c==1?-1:wire[row][2]);
            for(size_t t=c;t<wire[row].size();++t) {
                int card=wire[row][t];
                at[card].push_back(int(events.size()));
                events.push_back({row,last,card});
                last=card;
            }
        }
    }
    void evaluate() {
        int n=int(group.size());
        sort(group.begin(),group.end(),[&](int a,int b){return pos[a]<pos[b];});
        array<int,83> cursors{}, remaining;
        int offsetState=state;
        for(int r=0;r<pos[group.front()];++r) offsetState=advance_pm(offsetState);
        int panel=-1;
        int current[4]={};
        unsigned active=15;
        while(active) {
            int idx=2000;
            for(int x:group)
                if(cursors[x]<int(at[x].size())) idx=min(idx,at[x][cursors[x]]);
            if(idx==2000) break;
            auto [m,prev,y]=events[idx];
            ++cursors[y];
            if(m!=panel) {
                current[0]=current[1]=state;
                current[2]=current[3]=offsetState;
                panel=m;
            }
            int cnt=0;
            for(auto x:group) if(x!=prev) remaining[cnt++]=x;
            for(unsigned l=0;l<4;l++) if(active>>l&1) {
                if(cnt>1 || !(l&1)) current[l]=advance_pm(current[l]);
                if(!cnt || remaining[nearest(cnt,current[l])]!=y) {
                    active^=1u<<l;
                    rec[l].faults[idx]++;
                }
            }
        }
        for(int l=0;l<4;l++) if(active>>l&1) {
            rec[l].eligible[n]++;
            for(int x:group) rec[l].incidence[x]++;
        }
    }
    void subsets(int high,Row& pool) {
        if(!pool.empty()) {
            group=pool;
            evaluate();
        }
        if(pool.size()==4) return;
        for(int x=high-1;x>=0;--x) {
            pool.push_back(x);
            subsets(x,pool);
            pool.pop_back();
        }
    }
    void intervals() {
        for(int end=1;end<=83;end++) {
            group.clear();
            for(int i=end-1;i>=0;i--) {
                group.push_back(int(find(pos.begin(),pos.end(),i)-pos.begin()));
                evaluate();
            }
        }
    }
};
#ifndef SEGMENTS
int main(){
    vector<Row> wire(9);
    for(auto& panel:wire) {
        int n;
        cin>>n;
        panel.resize(n);
        for(int& x:panel) cin>>x;
        assert(cin);
    }
    for(int stop:{9,82,83}) for(int c:{1,3}) for(bool small:{false,true}) {
        Check ch(wire,c,stop);
        Row pool;
        if(small) ch.subsets(83,pool);
        else ch.intervals();
        for(auto& v:ch.rec) v.output();
    }
}
#endif
