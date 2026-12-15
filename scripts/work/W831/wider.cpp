// Existence for widths up to 83. One trie per direction. Each path fixes
// the lengths between observed starts and retains its two free ends.
#include "proof.cpp"
#define search rev_search
#include "../W818/project.cpp"
#undef search
namespace wide {
using L=uint64_t;
struct Node {
    int child=-1, next=-1;
    U start=0, step=0;
};
struct Index {
    vector<Node> nodes;
    bool ok[T][T+1]={};
    int h,last;
    bool backward;
    int add(int k,int a,int d){
        for(int i=nodes[k].child;i>=0;i=nodes[i].next)
            if(nodes[i].start==a && nodes[i].step==d)return i;
        int idx=nodes.size();
        nodes.push_back({-1,nodes[k].child,U(a),U(d)});
        nodes[k].child=idx;
        return idx;
    }
    void insert(proof::Wide bits,int lo){
        int x[T],n=0;
        while(bits){
            x[n++]=lo+project::Records::low(bits);
            bits&=bits-1;
        }
        int k=0;
        if(!backward)for(int j=0;j+1<n;j++)k=add(k,x[j],x[j+1]-x[j]);
        else for(int j=n-2;j>=0;j--)k=add(k,x[j],x[j+1]-x[j]);
        // A terminal is marked with a zero step. First and last start
        // are known from the parent edges, or equal for a single start.
        add(k,backward?x[0]:x[n-1],0);
    }
};
static Index ix[2];

struct Trial {
    Index &g;
    const U* bin;
    U *out,d[84]={};
    L nodes=0,leaf=0,tails=0;
    clock_t limit;
    void tick(){
        if(((++nodes)&65535)==0 && clock()>limit)throw 1;
    }
    bool done(){
        copy_n(d,84,out);
        return true;
    }
    // Look ahead through the opposite end. Bind every repeat during this
    // check and always restore the scratch choices, even on a hit.
    bool viable(int s,int end,int boundary){
        if(s==end)return true;
        tick();
        int i=bin[s],known=d[i];
        for(int size=known?known:16;size>=(known?known:2);size--){
            int e=min(g.h,s+size);
            if(e>end || e<=boundary || !g.ok[s][e])continue;
            d[i]=size;
            bool valid=viable(e,end,boundary);
            d[i]=known;
            if(valid)return true;
        }
        return false;
    }
    // Left-to-right: first solve the prefix from zero, then start the
    // suffix at the last observed cut.
    bool extend(int s,int a,int b){
        if(s==a && a!=g.h)return extend(b,g.h,b);
        if(s==g.h)return done();
        tick();
        int k=bin[s],known=d[k];
        for(int z=known?known:2;z<=(known?known:16);z++){
            int e=min(g.h,s+z);
            if(e>a || (s==b && e<=g.last) || !g.ok[s][e])continue;
            d[k]=z;
            if((a==g.h || known || viable(b,g.h,g.last)) && extend(e,a,b))return true;
        }
        d[k]=known;
        return false;
    }
    // Independent suffix first, then find predecessors until reaching 0.
    bool previous(int e){
        if(e==0)return done();
        tick();
        for(int s=e-2;s>=max(0,e-16);--s)if(g.ok[s][e]){
            int k=bin[s],old=d[k];
            if(old && old!=e-s)continue;
            d[k]=e-s;
            if(previous(s))return true;
            d[k]=old;
        }
        return false;
    }
    bool after(int s,int a){
        if(s==g.h){++tails;return previous(a);}
        tick();
        int i=bin[s],old=d[i];
        for(int len=16;len>=2;--len){
            if(old && len!=old)continue;
            int t=min(s+len,g.h);
            if(t<=g.last || !g.ok[s][t])continue;
            d[i]=len;
            if((old || viable(0,a,-1)) && after(t,a))return true;
        }
        d[i]=old;
        return false;
    }
    bool visit(int x,int outer=-1){
        tick();
        for(int i=g.nodes[x].child;i>=0;i=g.nodes[i].next){
            Node node=g.nodes[i];
            int a=node.start,s=node.step;
            if(!s){
                ++leaf;
                int f=outer<0?a:outer;
                if(g.backward){
                    if(viable(0,a,-1) && after(f,a))return true;
                }else if(viable(a,g.h,g.last) && extend(0,f,a))return true;
                continue;
            }
            int k=bin[a],old=d[k];
            if(old && old!=s)continue;
            d[k]=s;
            if(visit(i,outer<0?(g.backward?a+s:a):outer))return true;
            d[k]=old;
        }
        return false;
    }
};
}
extern "C" int prepare_wide(int h,int last,const U* edges,int use_proof){
    using namespace wide;
    auto &z=*project::job;
    assert(z.h==h && last==z.b);
    for(int dir=0;dir<=1;dir++){
        auto &g=ix[dir];
        g.backward=dir;g.h=h;g.last=last;
        g.nodes.clear();g.nodes.emplace_back();
        for(int s=0;s<h;s++)for(int e=s+1;e<=h;e++){
            int valid=edges[s*(h+1)+e];
            assert(valid==int(z.edge(s,e)));
            g.ok[s][e]=dir?z.edge(s,e):valid;
        }
        if(!dir && use_proof){
            assert(proof::records.size()==z.marks.size());
            for(auto part:proof::records)g.insert(part.marks,proof::baseclock);
        }else for(auto bits:z.marks)g.insert(bits,z.lo);
    }
    return int(ix[0].nodes.size()+ix[1].nodes.size());
}
extern "C" int decision(int dir,const U* bins,U* output,uint64_t* stats,double seconds){
    wide::Trial t{wide::ix[dir],bins,output,{},0,0,0,clock()+clock_t(seconds*CLOCKS_PER_SEC)};
    try{
        int pass=t.visit(0);
        stats[0]=t.nodes;stats[1]=t.leaf;stats[2]=t.tails;
        return pass;
    }catch(int){return -1;}
}
