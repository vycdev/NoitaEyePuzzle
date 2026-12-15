// Two independent routes. Only the forward route uses Walker. Only the
// projection route uses rev::Path. Zero is the unused-bin sentinel.
#include "../W818/project.cpp"
#define search search_forward
#include "../W800/forward.cpp"
#undef search

namespace cal {
using L=uint64_t;
struct Result {
    L nodes=0, failed_bar=0, failed_map=0, forced=0, forbidden=0, repeats=0;
    L local=0, exits=0, prefixes=0, total=0;
    vector<L> codes;
    clock_t limit;
    int q,cap;
    U d[16]={};
    void tick(){
        if((++nodes&65535)==0 && clock()>limit)throw 1;
    }
    void save(){
        L mult=1,code=0;
        for(int i=q-1;i>=0;i--){
            code=code*16+max(0,d[i]-1);
            if(!d[i])mult*=cap-1;
        }
        total+=mult;
        if(codes.size()>=2000000)throw 2;
        codes.push_back(code);
    }
};
static Result r;
struct Ahead {
    front::Walker w;
    const U *bin,*allowed,*required;
    int nearest[T];
    void walk(int s){
        if(s==w.length){r.save();return;}
        r.tick();
        if(!allowed[s]){++r.forbidden;return;}
        int k=bin[s],known=r.d[k],old=w.depth;
        int last=known?known:r.cap;
        // A seam failure at the next start leaves longer blocks possible.
        // Failures within the block rule out every longer choice here.
        for(int step=1;step<=last;step++){
            if(s+step>nearest[s]){++r.forced;break;}
            if(s+step<=w.length && !w.extend(s,s+step-1,0))break;
            if(step<2 || (known && step!=known))continue;
            r.d[k]=step;
            walk(min(s+step,w.length));
        }
        while(w.depth>old)*w.trail[--w.depth]=0;
        r.d[k]=known;
    }
    void run(){
        int next=T+32;
        for(int i=w.length-1;i>=0;--i){
            nearest[i]=next;
            if(required[i])next=i;
        }
        walk(0);
        r.failed_bar=w.adj;r.failed_map=w.clash;
    }
};

// Check the externally generated projections, or generate them with
// impossibilities pruned immediately on tiny and practice examples.
struct Middle {
    project::Records &z;
    const U* bin;
    int right;
    bool edge(int s,int e){
        return e-s<=r.cap && z.edge(s,e);
    }
    void finish(int s){
        if(s==z.h){r.save();return;}
        r.tick();
        int k=bin[s],old=r.d[k];
        for(int len=old?old:2;len<=(old?old:r.cap);++len){
            int e=min(s+len,z.h);
            if(!edge(s,e) || !z.post[e]){++r.failed_bar;continue;}
            r.d[k]=len;
            finish(e);
        }
        r.d[k]=old;
    }
    void prefix(int end){
        r.tick();
        if(end==0){++r.prefixes;finish(right);return;}
        for(int u=max(0,end-r.cap);u<=end-2;++u){
            if(!z.pre[u] || !edge(u,end))continue;
            int k=bin[u],old=r.d[k];
            if(old && old!=end-u)continue;
            r.d[k]=end-u;
            prefix(u);
            r.d[k]=old;
        }
    }
    void ends(int a,int b){
        ++r.local;
        int k=bin[b],old=r.d[k];
        for(int len=old?old:2;len<=(old?old:r.cap);len++){
            int e=min(b+len,z.h);
            if(e<=z.b || !edge(b,e) || !z.post[e])continue;
            ++r.exits;
            right=e;r.d[k]=len;
            prefix(a);
        }
        r.d[k]=old;
    }
    void take(int s,int e,int b){
        r.tick();
        if(!z.base.check(s,e)){++r.failed_map;return;}
        if(s<=z.a){ends(s,b);return;}
        for(int j=max(s-r.cap,z.lo);j<=s-2;j++){
            if(!z.pre[j] || !edge(j,s))continue;
            int k=bin[j],old=r.d[k];
            if(old && old!=s-j){++r.repeats;continue;}
            r.d[k]=s-j;
            take(j,s,b);
            r.d[k]=old;
        }
    }
    void streamed(){
        for(int s=max(0,z.b-r.cap+1);s<=z.b;s++)
            if(z.tail[s] && z.pre[s])take(s,z.b+1,s);
    }
    void stored(){
        using Rec=project::Records;
        for(auto bits:z.marks){
            r.tick();
            int first=z.lo+Rec::low(bits),s=first;
            bool ok=true;
            for(bits&=bits-1;bits;bits&=bits-1){
                int e=z.lo+Rec::low(bits),k=bin[s];
                if((r.d[k] && r.d[k]!=e-s) || e-s>r.cap){
                    ++r.repeats;ok=false;break;
                }
                r.d[k]=e-s;
                s=e;
            }
            if(ok)ends(first,s);
            fill_n(r.d,r.q,0);
        }
    }
};
}
extern "C" int tables(int route,int n,const U* lens,const U* g,int nr,const U* spans,int alphabet,
        int stop,int inv,int bar,int q,const U* bin,int cap,const U* allowed,const U* required,
        double seconds,uint64_t* out){
    using namespace cal;
    r=Result{};
    r.limit=clock()+seconds*CLOCKS_PER_SEC;
    r.q=q;r.cap=cap;
    assert(1<=q && q<=16 && cap<=16);
    try{
        if(route==0){
            Ahead a;
            a.bin=bin;a.allowed=allowed;a.required=required;
            a.w.prepare(n,lens,g,spans,nr,alphabet,stop,inv,cap,bar,2,alphabet-1);
            a.run();
        }else if(route==1){
            assert(project::job!=nullptr);
            Middle m{*project::job,bin,0};
            m.stored();
        }else{
            project::Records z;
            z.base.load(n,lens,g,spans,nr,alphabet,stop,inv,cap,bar,2,alphabet-1);
            U holes[T*9]={};
            z.setup(holes);
            Middle m{z,bin,0};
            m.streamed();
        }
    }catch(int reason){return -reason;}
    L stats[]={r.nodes,r.failed_bar,r.failed_map,r.forced,r.forbidden,r.repeats,
        r.local,r.exits,r.prefixes,r.total,r.codes.size()};
    copy_n(stats,11,out);
    return 0;
}
extern "C" void export_codes(uint64_t* out){
    copy(cal::r.codes.begin(),cal::r.codes.end(),out);
}
