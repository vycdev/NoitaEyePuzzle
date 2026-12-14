// Independent raw-state check for J. Keep a set of actual Schrage states
// for each permissible rank. Count discarded subsets exactly once.
#define ORIGINS
#include "weights.cpp"
#include <map>
#include <set>
struct Multi:Audit {
    string mode="origins";
    set<int> resets;
    void traverse(int row,int j,const set<int>& phase,U weight) {
        if(++calls>limit) {limited=true;return;}
        auto& panel=wire[row];
        for(;j<int(panel.size());j++) {
            int x=panel[j];
            if(slot[x]==-1) continue;
            int y=j?panel[j-1]:p;
            bool del=y>=0 && slot[y]!=-1;
            int old=slot[x];
            U accounted=0;
            if(old==-2) {
                slot[x]=-1;
                U w=ways();
                if(w) traverse(row,j+1,phase,w);
                accounted+=w;
            }
            if(!limited && x!=y && k>del) {
                map<int,set<int>> updated;
                for(int s:phase) {
                    int next=(skip && k-del==1)?s:step(s);
                    int rank=draw(next,k-del)+(del && y<x);
                    if(old<0 || old==rank) updated[rank].insert(next);
                }
                for(auto& item:updated) {
                    slot[x]=item.first;
                    U w=old<0?ways():weight;
                    if(!limited && w) traverse(row,j+1,item.second,w);
                    accounted+=w;
                }
            }
            slot[x]=old;
            assert(accounted<=weight);
            fail+=weight-accounted;
            return;
        }
        if(row+1<m) {
            set<int> options=resets;
            if(mode!="reset") options.insert(phase.begin(),phase.end());
            traverse(row+1,0,options,weight);
        } else pass+=weight;
    }
    void all() {
        wire.resize(m);
        for(auto& row:wire) {
            int length;cin>>length;
            row.resize(length);
            for(auto& x:row) cin>>x;
        }
        for(k=lo;k<=hi;k++) {
            pass=fail=0;calls=0;limited=false;
            start=seed;
            for(int low=0;low<=n-k && !limited;low++) {
                resets={seed,start};
                if(off==2) {resets.insert(step(seed));resets.insert(step(start));}
                if(mode!="origins") resets={off?start:seed};
                slot.fill(-2);
                slot[n]=k;
                fill_n(slot.begin(),low,-1);
                slot[low]=0;
                if(p>=0 && slot[p]==-2) {
                    for(int flag:{-1,-3}) {
                        slot[p]=flag;
                        U w=ways();
                        if(w && !limited) traverse(0,0,resets,w);
                    }
                } else traverse(0,0,resets,ways());
                start=step(start);
            }
            if(!limited) assert((pass+fail)==binom[n][k]);
            cout<<k<<" "<<limited<<" "<<min(limit,calls)<<" "<<display(pass)<<"\n";
        }
        cout.flush();
    }
};
int main(int argc,char** argv){
    for(int i=0;i<=83;++i) {
        binom[i][i]=binom[i][0]=1;
        for(int j=1;j<i;j++) binom[i][j]=binom[i-1][j-1]+binom[i-1][j];
    }
    while(true) {
        Multi a;
        if(argc>1) a.mode=argv[1];
        if(!(cin>>a.n>>a.m>>a.p>>a.seed>>a.off>>a.skip>>a.lo>>a.hi>>a.limit)) return 0;
        a.all();
    }
}
