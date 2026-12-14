#include "relation.hpp"
#include "rename.hpp"
static bool renameOnly=false;
#include "join.hpp"

// A word of reader ranks with optional spaces has only (#distinct+1)
// distinct choices of which class, if any, is the space. Maintain every
// still possible choice together. Audit mode uses inverse transport and
// the rank of the first occurrence rather than previous occurrence gaps.
struct Words {
    vector<Node> nodes;
    vector<int> link;
    const Text &source;
    int edge(int k,int value)const{
        int u=nodes[k].child;
        while(u && nodes[u].gap!=value) u=nodes[u].sibling;
        return u;
    }
    Words(const Text &source,int n,bool audit):nodes(1),link(source.size(),-1),source(source){
        nodes.reserve(1+n*source.size());
        for(int i=0;i<int(source.size());++i){
            int x=0,seen[83]={};
            for(int j=1;j<=n && i+j<=int(source.size());++j) {
                int l=source[i+j-1];
                int v=audit?(seen[l]?seen[l]:j):(seen[l]?j-seen[l]:0);
                if(!audit || !seen[l]) seen[l]=j;
                int k=edge(x,v);
                if(!k) {
                    k=nodes.size();
                    nodes.push_back({0,nodes[x].child,0,-1,v});
                    nodes[x].child=k;
                }
                x=k;
            }
            link[i]=nodes[x].head;
            nodes[x].head=i;
        }
    }
    template<class Fn> void each(int k,const Fn &f)const{
        if(!k) {f(0);return;} // a single representation of the empty string
        for(int a=nodes[k].head;a!=-1;a=link[a]) f(a);
        for(int c=nodes[k].child;c;c=nodes[c].sibling) each(c,f);
    }
};
struct Choice {
    int node,space;
    unsigned mask;
};
struct Outcome {
    set<pair<int,unsigned>> windows;
    List hits;
    I plain=0;
};
struct MaskSearch {
    const Words &index;
    const Setting &s;
    const Text &wire;
    int n,sep;
    bool audit;
    Budget &budget;
    Outcome out[2];
    Deck dest[2];
    U first[83]={},prev[83]={},act[83]={},rank[24]={};
    int best=0;
    void finish(Choice opt,bool fixed){
        index.each(opt.node,[&](int i){
            Hit h{}; h.off=i;
            int k=i;
            for(int j=0;j<n;++j) {
                int r=rank[j];
                int l=(opt.mask>>j&1)?sep:index.source[k++];
                h.key[l]=2*r;
            }
            for(int f=1;f>=!fixed;--f) {
                if(!f) for(auto &v:h.key) if(v) v+=act[v/2];
                out[f].windows.emplace(i,opt.mask);
                out[f].plain+=opt.mask==0;
                out[f].hits.push_back(h);
            }
        });
    }
    void visit(const Deck &d,int t,const Choice *opts,int count,bool fixed){
        best=max(t,best);
        if(t==n){
            for(int i=0;i<count;++i) finish(opts[i],fixed);
            return;
        }
        int r=audit?int(d[wire[t]]):int(find(d.begin(),d.end(),wire[t])-d.begin());
        if(!r) return;
        Choice next[25];
        int used=0,old=prev[r];
        for(int i=0;i<count;++i){
            auto a=opts[i];
            if(!a.space && !old) next[used++]={a.node,r,1u<<t};
            if(a.space==r){
                a.mask|=1u<<t;
            }else{
                int code=0;
                if(audit){
                    int j=first[r]?first[r]:t+1;
                    code=j-__builtin_popcount(a.mask&((1u<<j)-1));
                }else if(old){
                    code=t+1-old-__builtin_popcount(a.mask>>old);
                }
                a.node=index.edge(a.node,code);
                if(!a.node) continue;
            }
            next[used++]=a;
        }
        if(!used) return;
        rank[t]=r;
        prev[r]=t+1;
        if(!old) first[r]=t+1;
        for(int a=0;a<2;++a){
            budget.visit();
            if(!old) act[r]=a;
            Deck dd;
            if(audit){
                for(int j=0;j<83;++j){
                    int u=d[j];
                    dd[j]=dest[a][u==0?r:(u==r?0:u)];
                }
            }else dd=s.move(d,r,a);
            visit(dd,t+1,next,used,fixed && (!old || act[r]==a));
        }
        prev[r]=old;
        if(!old) first[r]=0;
    }
    MaskSearch(const Words &index,const Setting &s,const Text &wire,int n,int sep,bool audit,Budget &b):
               index(index),s(s),wire(wire),n(n),sep(sep),audit(audit),budget(b){
        Deck d=s.d;
        if(audit) for(int j=0;j<83;++j){
            d[s.d[j]]=j;
            for(int h:{0,1}) dest[h][s.q[h][j]]=j;
        }
        Choice initial{0,0,0};
        visit(d,0,&initial,1,true);
    }
};

void solve(int l,int cell,const Setting &s,const Text &a,const Text &b,
           const Words &index,int m,int n,int sep,bool audit){
    Budget budget;
    MaskSearch x(index,s,a,m,sep,audit,budget), y(index,s,b,n,sep,audit,budget);
    cout<<l<<' '<<cell<<' '<<budget.visits<<' '<<x.best<<' '<<y.best;
    if(renameOnly){
        auto &left=x.out[0].hits;
        auto &right=y.out[0].hits;
        auto solve=audit?relabel::unary:relabel::binary;
        auto minval=solve(left,right,sep+1);
        cout<<' '<<left.size()<<' '<<right.size();
        minval.print();
        cout<<endl;
        return;
    }
    for(int f=0;f<2;++f){
        for(auto *o:{&x.out[f],&y.out[f]}) {
            cout<<' '<<o->windows.size()<<' '<<o->hits.size()<<' '<<o->plain;
        }
        bool found=false;
        if(!audit) {
            Directory posting(y.out[f].hits);
            for(auto &h:x.out[f].hits) {
                found=posting.query(h,[&](const Hit &k){
                    budget.join();
                    assert(mergeable(h.key,k.key));
                    return true;
                });
                if(found) break;
            }
        } else {
            Divide cert{budget};
            Group first,second;
            for(auto &h:x.out[f].hits) first.push_back(&h.key);
            for(auto &h:y.out[f].hits) second.push_back(&h.key);
            found=cert.cross(first,second);
        }
        cout<<' '<<found;
    }
    cout<<' '<<budget.joins<<endl;
}
int main(int argc,char **argv){
    assert(argc==3);
    int audit=stoi(argv[1]);
    auto menu=settings();
    renameOnly=stoi(argv[2])>=2;
    if(stoi(argv[2])%2) {
        int l,c,m,n,sep;
        string source,a,b;
        while(cin>>l>>c>>m>>n>>sep>>source>>a>>b) {
            Text x,y,txt;
            for(auto v:source) txt.push_back(v-'A');
            for(auto v:a) x.push_back(v-'!');
            for(auto v:b) y.push_back(v-'!');
            Words idx(txt,max(m,n),audit);
            solve(l,c,menu[c],x,y,idx,m,n,sep,audit);
        }
        return 0;
    }
    for(int l=0;l<2;++l) {
        auto book=readtext(lang[l]);
        book.erase(remove(book.begin(),book.end(),spaceCode[l]),book.end());
        Words index(book,24,audit);
        for(int c=0;c<12;++c)
            solve(l,c,menu[c],excerpt(c,0),excerpt(c,1),index,24,20,spaceCode[l],audit);
    }
}
