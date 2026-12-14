// Completely enumerate both primary menus under carry and mixed resets.
// A tape phase belongs to the panel where its last segment began.
#define SEGMENTS
#include "recheck.cpp"
#undef SEGMENTS

struct CheckSegments: Check {
    using Check::Check;
    int good[4][2][84]{};
    int examined=0,weak[84]{};
    void scan() {
        ++examined;
        sort(group.begin(),group.end(),[&](int a,int b){return pos[a]<pos[b];});
        int initial[4]={state,state,state,state};
        for(int i=0;i<pos[group.front()];i++) initial[2]=advance_pm(initial[2]);
        initial[3]=initial[2];
        int stream[4][9]{},last=-1;
        int alive=15;
        array<int,83> cursor{},valid;
        bool bare=true;
        int leader[256]{},visit=0;
        while(alive || bare) {
            int idx=2000;
            for(int x:group) if(cursor[x]<int(at[x].size())) idx=min(idx,at[x][cursor[x]]);
            if(idx==2000) break;
            auto [m,prev,y]=events[idx];
            cursor[y]++;
            int size=0;
            for(int x:group) if(x!=prev) valid[size++]=x;
            if(m!=last) visit=0;
            if(size==int(group.size())) {
                if(leader[visit] && leader[visit]!=y+1) bare=false;
                leader[visit]=y+1;
            }
            ++visit;
            for(int l=0;l<4;l++) if(alive&(1<<l)) {
                if(m!=last) {
                    // Start a new independent segment after every valid prefix.
                    if(last<0) stream[l][0]=initial[l];
                    if(m) stream[l][m]=initial[l];
                }
                bool any=false;
                for(int j=0;j<=m;j++) if(stream[l][j]) {
                    int& s=stream[l][j];
                    if(size!=1 || !(l&1)) s=advance_pm(s);
                    if(!size || valid[nearest(size,s)]!=y) s=0;
                    else any=true;
                }
                if(!any) alive^=1<<l;
            }
            last=m;
        }
        if(bare) weak[group.size()]++;
        for(int l=0;l<4;l++) if(alive&(1<<l)) {
            ++good[l][1][group.size()];
            if(last<0 || stream[l][0]) ++good[l][0][group.size()];
        }
    }
    void enumerate(int slot,int left,bool contiguous) {
        if(!group.empty()) scan();
        if(!left) return;
        for(int i=slot;i<83;i++) {
            group.push_back(int(find(pos.begin(),pos.end(),i)-pos.begin()));
            enumerate(i+1,left-1,contiguous);
            group.pop_back();
            if(contiguous && !group.empty()) break;
        }
    }
};
int main(int argc,char**){
    vector<Row> wire(9);
    for(auto& panel:wire) {
        int n;cin>>n;
        panel.resize(n);
        for(int& x:panel) cin>>x;
        assert(cin);
    }
    for(int stop:{9,82,83}) for(int c:{1,3}) for(bool small:{false,true}) {
        CheckSegments a(wire,c,stop);
        a.enumerate(0,small?4:83,!small);
        if(argc>1) {
            cout<<stop<<" "<<c<<" "<<small<<" "<<a.examined;
            for(int x:a.weak) cout<<" "<<x;
            cout<<endl;
            continue;
        }
        for(int l=0;l<4;l++) {
            cout<<stop<<" "<<c<<" "<<small<<" "<<l<<" "<<a.examined;
            for(auto& counts:a.good[l]) for(auto v:counts) cout<<" "<<v;
            cout<<endl;
        }
    }
}
