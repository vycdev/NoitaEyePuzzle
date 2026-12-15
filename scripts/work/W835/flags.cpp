#include "core.hpp"

// A keeps a binary flag per bound slot. B retains up to two exceptional
// ordinals in the list of first uses and no table of flag values.
struct Flags {
    Budget b{};
    I mass[3][33]={};
    int best[3]={};
    uint64_t hash=0;
    void add(int k,int t,int count,int r,int end,I s) {
        b.visit();
        mass[k][t]+=count;
        best[k]=max(best[k],t);
        hash=hash*1000000007+((s*83+r)*6+2*k+end);
    }
    void check(const Flags &o,int n)const{
        assert(b.visits==o.b.visits && hash==o.hash);
        for(int k:{0,1,2})for(int t=1;t<=n;++t)assert(mass[k][t]==o.mass[k][t]);
    }
};
struct PhysicalFlags {
    static I inverse(){static const I x=jump(1,P-2);return x;}
    const Model &m;
    const Text &wire;
    const Trie &trie;
    Flags out{};
    int previous[83]={},bits[83]={},exception[83]={};
    void walk(Deck a,I s,int node,int t,int used){
        if(t==trie.depth)return;
        int r=find(a.begin(),a.end(),wire[t])-a.begin();
        if(!r)return;
        int before=previous[r];
        int child=trie.edge(node,before?t+1-before:0);
        if(!child)return;
        previous[r]=t+1;
        for(int side=before?bits[r]:0;side<2;++side){
            bits[r]=side;
            auto next=a;
            I state=s;
            m.move(next,state,r,side);
            for(int change=before?exception[r]:0;change<=1;++change){
                int more=used+(!before && change);
                if(more>2)continue;
                exception[r]=change;
                I z=state;
                if(change)z=z*(m.extra?inverse():G)%P;
                out.add(more,t+1,trie.nodes[child].count,r,side,z);
                walk(next,z,child,t+1,more);
                if(before)break;
            }
            if(before)break;
        }
        previous[r]=before;
    }
};
struct PositionFlags {
    const Model &m;
    const Text &wire;
    const Library &lib;
    const vector<I> &jumps;
    Flags out{};
    int first[83]={},sides[83]={},ordinal[83]={};
    void walk(Inverse p,int t,int i,int j,int distinct,int a,int b){
        if(t==lib.gaps.depth)return;
        int r=p.pos[wire[t]];
        if(!r)return;
        bool fresh=!first[r];
        auto [lo,hi]=lib.narrow(i,j,t,fresh?t+1:first[r]);
        if(lo==hi)return;
        if(fresh){
            first[r]=t+1;
            ordinal[r]=++distinct;
        }
        for(int h=0;h<=fresh;++h){
            if(fresh)sides[r]=h;
            for(int mark=0;mark<=int(fresh && !b);++mark){
                int left=a,right=b;
                if(mark)(a?right:left)=distinct;
                bool odd=(ordinal[r]==left || ordinal[r]==right);
                Inverse next=p;
                next.step(r,sides[r],m.n,m.extra^odd,jumps);
                out.add(bool(left)+bool(right),t+1,hi-lo,r,sides[r],jumps[next.spent]);
                walk(next,t+1,lo,hi,distinct,left,right);
            }
        }
        if(fresh)first[r]=0;
    }
};
struct Test {
    const Library &lib;
    const Model &m;
    const Text &wire;
    Times seconds{};
    Flags check(){
        PhysicalFlags f{m,wire,lib.gaps};
        f.walk(m.deck,m.seed,0,0,0);
        seconds.add(seconds.a);
        auto s=jump_table(m.seed,83,lib.gaps.depth);
        PositionFlags g{m,wire,lib,s};
        g.walk(Inverse(m.deck),0,0,lib.first.size(),0,0,0);
        seconds.add(seconds.b);
        f.out.check(g.out,lib.gaps.depth);
        return f.out;
    }
};
void small(){
    Text b;
    vector<int> starts;
    int n=4;
    for(int u=0;u<81;++u){
        starts.push_back(b.size());
        for(int v=u,t=0;t<n;++t,v/=3)b.push_back(v%3);
    }
    Library lib(b,starts,n);
    Deck d;
    iota(d.begin(),d.end(),0);
    int checks=0;
    for(int e:{0,1}){
        Model m{d,4,e,S};
        // Explicit full tables over three symbols. Use the default on
        // unseen names and fix their slots in order to count partial tables.
        I oracle[256][3]={};
        do {
            for(int ends=0;ends<8;++ends)for(int changed=0;changed<7;++changed){
                for(int i:starts){
                    int seen=0,num=0;
                    Deck cards=m.deck;
                    I state=S;
                    for(int t=0;t<n;++t) {
                        int l=b[i+t],r=d[1+l];
                        seen|=1<<l;
                        num=num*4+cards[r];
                        Model update=m;
                        update.extra^=(changed>>l)&1;
                        update.move(cards,state,r,(ends>>l)&1);
                    }
                    if((ends|changed)&~seen)continue;
                    int prior=0;
                    bool ok=true;
                    for(int l=0;l<3;++l)if(!(seen>>l&1)){
                        ok&=prior<d[1+l];
                        prior=d[1+l];
                    }
                    if(ok)++oracle[num][__builtin_popcount(changed)];
                }
            }
        }while(next_permutation(d.begin()+1,d.begin()+4));
        for(int u=0;u<256;++u){
            Text w;
            for(int j:{6,4,2,0})w.push_back((u>>j)&3);
            auto ans=Test{lib,m,w}.check();
            for(int k:{0,1,2})assert(ans.mass[k][4]==oracle[u][k]);
            ++checks;
        }
    }
    cout<<"small "<<checks<<endl;
}
int main(){
    int control;
    cin>>control;
    if(control)small();
    int count,n;
    string file;
    while(cin>>file>>count){
        auto b=readtext(file);
        vector<int> starts(count);
        for(auto &i:starts)cin>>i;
        Library lib(b,starts,32);
        cin>>n;
        while(n--){
            string tag;
            int k;
            Model m{};m.n=83;
            cin>>tag>>m.seed>>m.extra>>k;
            for(auto &v:m.deck){int j;cin>>j;v=j;}
            Text w(32);
            for(auto &v:w){int j;cin>>j;v=j;}
            assert(cin);
            Test probe{lib,m,w};
            auto out=probe.check();
            if(control)assert(out.mass[k][32]);
            cout<<tag<<" "<<out.b.visits<<" "<<out.hash<<" "<<probe.seconds.a<<" "<<probe.seconds.b;
            for(int j:{0,1,2})cout<<" "<<out.best[j]<<" "<<out.mass[j][24]<<" "<<out.mass[j][32];
            cout<<endl;
        }
    }
}
