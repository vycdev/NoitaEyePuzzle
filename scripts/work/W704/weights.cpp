// Second proof for E/F. Keep all schedules separate and charge failures
// by the exact number of combinations * remaining schedules. No phase sets.
#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
#include <string>
using namespace std;
using U=__uint128_t;
U binom[84][84];
string display(U v) {
    string s;
    do {s.push_back('0'+v%10);v/=10;} while(v);
    reverse(s.begin(),s.end());
    return s;
}
int step(int s) {
    long v=16807L*(s%127773)-2836L*(s/127773);
    return int(v>0?v:v+2147483647);
}
int draw(int s,int n) {
    long v=(n-1)*long(s);
    return int(v/2147483647+(v%2147483647>=1073741824));
}
struct Audit {
    int n,m,p,seed,off,skip,lo,hi,k,start;
    vector<vector<int>> wire;
    long limit,calls=0;
    bool limited=false;
    U fail=0,pass=0,carried=0;
    // -3 required, -2 free, -1 excluded, otherwise exact index
    array<int,84> slot;
    U ways() const {
        int wanted=0,free=0;
        U total=1;
        for(int i=0;i<=n;i++) {
            int v=slot[i];
            if(v==-2) ++free;
            else if(v==-3) ++wanted;
            else if(v>=0) {
                int need=v-wanted;
                if(need<0 || need>free) return 0;
                total*=binom[free][need];
                wanted=v+1;
                free=0;
            }
        }
        return total;
    }
    void visit(int row,int j,int state,U weight,bool continued) {
        if(++calls>limit) {limited=true;return;}
        auto& panel=wire[row];
        for(;j<int(panel.size());j++) {
            int x=panel[j];
            if(slot[x]==-1) continue;
            int y=j?panel[j-1]:p;
            bool del=y>=0 && slot[y]!=-1;
            int next=skip && k-del==1?state:step(state);
            int ord=draw(next,k-del)+(del && y<x);
            bool ok=x!=y && k>del;
            if(slot[x]>=0) {
                if(!ok || slot[x]!=ord) {
                    fail+=weight<<(m-1-row);
                    return;
                }
                state=next;
                continue;
            }
            int old=slot[x];
            U absent=0,present=0;
            if(old==-2) {
                slot[x]=-1;
                absent=ways();
                if(absent) visit(row,j+1,state,absent,continued);
            }
            if(ok && !limited) {
                slot[x]=ord;
                present=ways();
                if(present) visit(row,j+1,next,present,continued);
            }
            slot[x]=old;
            assert(absent+present<=weight);
            fail+=(weight-absent-present)<<(m-1-row);
            return;
        }
        if(row+1<m) {
            visit(row+1,0,state,weight,continued);
            if(!limited) visit(row+1,0,start,weight,false);
        } else {
            pass+=weight;
            if(continued) carried+=weight;
        }
    }
    void run() {
        wire.resize(m);
        for(auto& row:wire) {
            int length;cin>>length;
            row.resize(length);
            for(auto& x:row) cin>>x;
        }
        for(k=lo;k<=hi;k++) {
            pass=fail=carried=0;calls=0;limited=false;
            start=seed;
            for(int low=0;low<=(off?n-k:0) && !limited;low++) {
                slot.fill(-2);
                slot[n]=k;
                if(off) {
                    fill_n(slot.begin(),low,-1);
                    slot[low]=0;
                }
                if(p>=0 && slot[p]==-2) {
                    for(int flag:{-1,-3}) {
                        slot[p]=flag;
                        U w=ways();
                        if(w && !limited) visit(0,0,start,w,true);
                    }
                } else visit(0,0,start,ways(),true);
                start=step(start);
            }
            if(!limited) assert((pass+fail)==(binom[n][k]<<(m-1)));
            cout<<k<<" "<<limited<<" "<<min(limit,calls)<<" "<<display(fail)
                <<" "<<display(pass)<<" "<<display(carried)<<"\n";
        }
        cout.flush();
    }
};
#ifndef ORIGINS
int main(){
    for(int i=0;i<=83;++i) {
        binom[i][i]=binom[i][0]=1;
        for(int j=1;j<i;j++) binom[i][j]=binom[i-1][j-1]+binom[i-1][j];
    }
    while(true) {
        Audit a;
        if(!(cin>>a.n>>a.m>>a.p>>a.seed>>a.off>>a.skip>>a.lo>>a.hi>>a.limit)) return 0;
        a.run();
    }
}
#endif
