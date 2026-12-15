#include "core.hpp"
struct Raw {
    Key slot{},bits{};
    bool fixed=true,unique=true;
    int offset=0,extra=0;
};
struct Read {
    const Text &source,&wire;
    const Model &m;
    const Trie &trie;
    int n;
    vector<array<unsigned,24>> masks;
    vector<Raw> records{};
    Budget budget{};
    int rank[24]={},side[24]={};
    void hit(int off){
        Raw x{};
        x.offset=off;
        bool occupied[83]={};
        auto d=m.deck;
        I s=m.seed;
        for(int i=0;i<n;++i){
            unsigned eq=0;
            for(int j=0;j<i;++j)if(rank[i]==rank[j])eq|=1u<<j;
            assert(!(masks[off][i]&~eq));
            int c=source[off+i],r=rank[i];
            assert(d[r]==wire[i]);
            m.move(d,s,r,side[i]);
            if(!x.slot[c]){
                x.extra+=occupied[r];
                occupied[r]=true;
                x.slot[c]=r;
            }
            assert(x.slot[c]==r);
            x.bits[c]|=1u<<side[i];
            x.fixed&=x.bits[c]!=3;
        }
        x.unique=!x.extra;
        records.push_back(x);
    }
    void visit(const Inverse &p,int t,const vector<int> &nodes,const vector<I> &jumps){
        if(t==n){
            for(int v:nodes)trie.each(v,[&](int i){hit(i);});
            return;
        }
        int r=p.pos[wire[t]];
        if(!r)return;
        vector<int> next;
        for(int v:nodes){
            int u=trie.edge(v,0);
            if(u)next.push_back(u);
            for(int j=0;j<t;++j)if(rank[j]==r && (u=trie.edge(v,t-j)))next.push_back(u);
        }
        if(next.empty())return;
        rank[t]=r;
        for(int e:{0,1}){
            budget.visit();side[t]=e;
            Inverse q=p;q.step(r,e,83,m.extra,jumps);
            visit(q,t+1,next,jumps);
        }
    }
    void run(){
        masks.resize(source.size());
        trie.each(0,[&](int off){
            for(int i=0;i<n;++i)for(int j=0;j<i;++j)if(source[off+i]==source[off+j])
                masks[off][i]|=1u<<j;
        });
        visit(Inverse(m.deck),0,{0},jump_table(m.seed,83,n));
    }
    void show(){
        set<int> offsets;
        I fixed=0,unique=0;
        int lo=30,hi=0;
        for(auto &x:records){
            offsets.insert(x.offset);fixed+=x.fixed;unique+=x.unique;
            lo=min(lo,x.extra);hi=max(hi,x.extra);
        }
        cout<<" "<<records.size()<<" "<<offsets.size()<<" "<<fixed<<" "<<unique<<" "
            <<lo<<" "<<hi<<" "<<budget.visits;
    }
};
int main(){
    string file,tag;
    int space,n,limit;
    while(cin>>file>>space>>limit>>n){
        Text book=readtext(file);
        Trie trie(book,space,24,limit);
        while(n--){
            Model m{};m.n=83;
            cin>>tag>>m.seed>>m.extra;
            for(auto &v:m.deck){int j;cin>>j;v=j;}
            Text a(24),b(20);
            for(auto w:{&a,&b})for(auto &v:*w){int j;cin>>j;v=j;}
            assert(cin);
            Read left{book,a,m,trie,24,{}},right{book,b,m,trie,20,{}};
            left.run();right.run();
            cout<<tag;
            left.show();right.show();
            Budget budget;
            set<pair<int,int>> pairs,permanent;
            int counts[4]={};
            for(auto &x:left.records)for(auto &y:right.records){
                budget.join();
                bool match=true,same=true;
                for(int l=0;l<=space;++l)if(x.slot[l] && y.slot[l]){
                    match&=x.slot[l]==y.slot[l];
                    same&=x.bits[l]==y.bits[l];
                }
                // Independent direct crossing over the literal positions.
                bool check=true;
                for(int i=0;i<24;++i)for(int j=0;j<20;++j)if(book[x.offset+i]==book[y.offset+j])
                    check&=x.slot[book[x.offset+i]]==y.slot[book[y.offset+j]];
                assert(check==match);
                if(match)pairs.emplace(x.offset,y.offset);
                if(!match)++counts[0];
                else if(!(x.fixed && y.fixed))++counts[1];
                else if(!same)++counts[2];
                else {++counts[3];permanent.emplace(x.offset,y.offset);}
            }
            for(int cnt:counts)cout<<" "<<cnt;
            cout<<" "<<pairs.size()<<" "<<permanent.size()<<endl;
        }
    }
}
