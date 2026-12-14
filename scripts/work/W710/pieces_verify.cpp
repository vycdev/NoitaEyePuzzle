#include "stride.cpp"
#include <unordered_set>
// Rebuild both local sets by stride intersections. A trie of the long
// block's letter occurrences rejects whole branches of offsets.
namespace audit_blocks {
using M=uint64_t;
struct Interval {
    int t,k;
    M mask()const{return ((M(1)<<k)-1)<<t;}
};
struct Node {
    vector<pair<M,int>> edges;
    int count=0;
};
struct Tree {
    vector<Node> nodes;
    vector<int> priority;
    const Wire& wire;
    unordered_set<M> physical;
    bool gap;
    Tree(const Wire& w,const U* text,int n,bool gaps):wire(w),gap(gaps){
        nodes.emplace_back();
        int freq[30]={};
        for(int i=0;i<n;i++) ++freq[text[i]];
        for(int i=0;i<30;i++) if(freq[i]) priority.push_back(i);
        sort(priority.begin(),priority.end(),[&](int a,int b){return freq[a]>freq[b];});
    }
    void add(const M* positions){
        int root=0;
        for(int c:priority){
            int next=0;
            for(auto& edge:nodes[root].edges) if(edge.first==positions[c]){
                next=edge.second;
                break;
            }
            if(!next){
                next=nodes.size();
                nodes[root].edges.emplace_back(positions[c],next);
                nodes.emplace_back();
            }
            root=next;
        }
        ++nodes[root].count;
    }
    bool supports(M times)const{
        if(gap) return physical.count(times);
        Mask choice=bit(83)-2;
        int j=__builtin_ctzll(times);
        times&=times-1;
        while(times && choice){
            int t=__builtin_ctzll(times);
            choice&=wire.later[t][j];
            j=t; times&=times-1;
        }
        return choice!=0;
    }
    int64_t query(const M* p,int level,int node)const{
        if(level==(int)priority.size()) return nodes[node].count;
        M x=p[priority[level]];
        int64_t sum=0;
        for(auto& e:nodes[node].edges)
            if(!x || !e.first || supports(x|e.first)) sum+=query(p,level+1,e.second);
        return sum;
    }
    void scan(const U* text,int n,Interval iv,bool big,int64_t* stats){
        for(int i=0;i+iv.k<=n;i++){
            int last[30]; fill(last,last+30,-1);
            Mask stride[30];
            M visits[30]={};
            int j=0;
            for(;j<iv.k;j++){
                int a=text[i+j],t=iv.t+j;
                if(last[a]<0) stride[a]=bit(83)-2;
                else if(!(stride[a]&=wire.later[t][last[a]])) break;
                last[a]=t;
                visits[a]|=M(1)<<t;
            }
            if(j==iv.k){
                if(big){++stats[0];add(visits);}
                else{++stats[1];stats[2]+=query(visits,0,0);}
            }
        }
    }
};
}
extern "C" void audit_pieces(const U* deck,const U* y,int prev,const U* text,int n,
                          const uint64_t* paths,int np,int a,int h,int b,int k,int64_t* stats){
    using namespace audit_blocks;
    Wire w(N,deck,y,prev,64);
    Tree tree(w,text,n,a+h!=b);
    Interval x{a,h},z{b,k};
    if(h<k) swap(x,z);
    if(tree.gap) for(int i=0;i<np;i++) tree.physical.insert(paths[i]&(x.mask()|z.mask()));
    tree.scan(text,n,x,true,stats);
    if(!stats[0]) stats[1]=-1;
    else tree.scan(text,n,z,false,stats);
}
