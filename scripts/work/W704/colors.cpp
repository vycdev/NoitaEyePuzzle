// Second two-phase census: explicit visits, one graph per subset.
#define SEGMENTS
#include "recheck.cpp"
#undef SEGMENTS

struct Color:Check {
    using Check::Check;
    int seen=0,freq[84]{};
    bool pass() {
        int selected[9][160],visits[9]{};
        array<bool,83> in{};
        for(int x:group) in[x]=true;
        for(int x:group) for(int id:at[x]) {
            int m=events[id].panel;
            selected[m][visits[m]++]=id;
        }
        for(int i=0;i<9;i++) sort(selected[i],selected[i]+visits[i]);
        int edges[9]{},side[9]{};
        for(int i=0;i<9;i++) for(int j=0;j<i;j++) {
            for(int t=0;t<min(visits[i],visits[j]);t++) {
                auto a=events[selected[i][t]],b=events[selected[j][t]];
                if(a.card==b.card) continue;
                if(a.prior==b.prior || ((a.prior<0 || !in[a.prior]) &&
                                       (b.prior<0 || !in[b.prior]))) {
                    edges[i]|=1<<j;edges[j]|=1<<i;
                    break;
                }
            }
        }
        for(int i=0;i<9;i++) if(!side[i]) {
            side[i]=1;
            int open=1<<i;
            while(open) {
                int x=__builtin_ctz(open);open&=open-1;
                for(int v=edges[x];v;v&=v-1) {
                    int y=__builtin_ctz(v);
                    if(side[y]==side[x]) return false;
                    if(!side[y]) {side[y]=-side[x];open|=1<<y;}
                }
            }
        }
        return true;
    }
    void all(int i,bool intervals) {
        if(!group.empty()) {
            ++seen;
            if(pass()) ++freq[group.size()];
        }
        if(!intervals && group.size()==4) return;
        for(int j=i;j<83;j++) {
            if(intervals && !group.empty() && j!=i) break;
            group.push_back(intervals?int(find(pos.begin(),pos.end(),j)-pos.begin()):j);
            all(j+1,intervals);
            group.pop_back();
        }
    }
};
int main(){
    vector<Row> wire(9);
    for(auto& panel:wire) {
        int n;cin>>n;panel.resize(n);
        for(auto& x:panel) cin>>x;
        assert(cin);
    }
    for(int c:{1,3}) for(int stop:{0,9,82}) {
        Color ch(wire,c,stop?stop:9);
        ch.all(0,stop!=0);
        cout<<c<<" "<<stop<<" "<<ch.seen;
        for(auto v:ch.freq) cout<<" "<<v;
        cout<<endl;
    }
}
