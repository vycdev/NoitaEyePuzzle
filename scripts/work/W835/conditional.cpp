#include "core.hpp"
// Reuse only the W714 fragment/edit checks and their small test harness.
// Renaming main removes its implicit return. Only invoke the small-test
// arm, which returns explicitly. The other branch belongs to W714.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main w714_main
#include "../W714/bounds.cpp"
#undef main
#pragma clang diagnostic pop

struct Carry {
    const Model &m;
    const Text &wire;
    const vector<I> &jumps;
    int width,id;
    Budget &budget;
    Grouped &all;
    Deck bound{},label{};
    uint32_t mask=0;
    Text word=Text(24);
    I total=0;
    template<bool rev,class State>
    void dfs(const State &d,I s,int t,int used){
        if(t==24) {
            all[mask].push_back({id,mask,word});
            ++total;
            return;
        }
        int r;
        if constexpr(rev)r=d.pos[wire[t]];
        else r=find(d.begin(),d.end(),wire[t])-d.begin();
        if(!r)return;
        int old=bound[r];
        if(!old && used==width)return;
        word[t]=label[r];
        for(int e=0;e<2;++e)if(!old || e+1==old) {
            budget.visit();
            bound[r]=e+1;
            auto next=d;
            I z=s;
            if constexpr(rev)next.step(r,e,83,m.extra,jumps);
            else m.move(next,z,r,e);
            dfs<rev>(next,z,t+1,used+!old);
            if(t==23)break;
        }
        bound[r]=old;
    }
    void test(const Hit &h,bool audit) {
        iota(label.begin(),label.end(),30);
        bound.fill(0);mask=0;
        int n=0;
        for(int c=0;c<30;++c)if(int v=h.key[c]){
            ++n;
            label[v/2]=c;mask|=1u<<c;
            bound[v/2]=1+v%2;
        }
        if(audit)dfs<true>(Inverse(m.deck),0,0,n);
        else dfs<false>(m.deck,m.seed,0,n);
    }
};
int main(int argc,char **argv){
    if(argc==3){assert(string(argv[2])=="1");return w714_main(argc,argv);}
    bool audit=argc>1;
    for(int l=0;l<2;++l){
        auto b=readtext(lang[l]);
        vector<int> starts;
        for(int i=0;i+64<=int(b.size());++i)if(!i || b[i-1]==spaceCode[l])starts.push_back(i);
        Library lib(b,starts,20);
        Grouped all;
        I paths[12]={};
        for(int j=0;j<12;++j){
            Model m{};m.n=83;
            cin>>m.seed>>m.extra;
            for(auto &c:m.deck){int i;cin>>i;c=i;}
            Text a(24),z(20);
            for(auto w:{&a,&z})for(auto &c:*w){int i;cin>>i;c=i;}
            assert(cin);
            auto states=jump_table(m.seed,83,24);
            Budget budget;
            auto rows=audit?Backward{m,lib,z,budget,states}.collect(20):Forward{m,lib,z,budget}.collect(20);
            sort_hits(rows);
            Carry search{m,a,states,spaceCode[l]+1,j,budget,all};
            int survive=0;
            for(auto &x:rows){
                I before=search.total;
                search.test(x,audit);
                survive+=search.total>before;
            }
            paths[j]=search.total;
            cout<<"L "<<l<<" "<<j<<" "<<rows.size()<<" "<<survive<<" "<<budget.visits<<endl;
        }
        Summary stats[12];
        for(auto &[mask,group]:all) {
            Factor(audit,mask).solve(b,group);
            for(auto &p:group) {
                p.edit=audit?distanceDP(b,p):distanceBits(b,p);
                stats[p.cell].put(p);
            }
        }
        for(int j=0;j<12;++j){
            assert(stats[j].count==paths[j]);
            cout<<"S ";
            stats[j].show(l,j);
        }
    }
}
