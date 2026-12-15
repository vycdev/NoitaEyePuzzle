#include <numeric>
#include <unordered_map>
// Count each surviving clipped path once at its least number of changed
// groups. The odd runs before and after the core factor independently.
#include "switch.cpp"
namespace distribution {
using namespace project;
struct Piece {
    W weight;
    int at[6];
};
struct Shape {
    Records& z;
    cycle::Cover cover;
    int tr[T]={},a[32],b[32],f,l,r;
    const U* odd;
    vector<Piece> left[T],right[T];
    W hist[86]={};
    L expanded=0;
    explicit Shape(Records& rec,int frame,const U* ranges):
        z(rec),f(frame),l(33-frame),r(104-frame),odd(ranges){
        assert(z.a==l+3 && z.b==r-6);
    }
    void before(int origin,int e){
        if(e<=l){
            Piece a{};a.weight=z.pre[e];
            copy_n(tr+l,3,a.at);
            left[origin].push_back(a);
            return;
        }
        for(int s=max(0,e-16);s<e;s++)if(z.pre[s] && z.edge(s,e)){
            fill(tr+s,tr+e,s);
            before(origin,s);
        }
    }
    void after(int origin,int s){
        W weight=0;
        for(int e=max(z.b+1,s+1);e<=min(z.h,s+16);e++)if(z.post[e] && z.edge(s,e)){
            if(e>r)weight+=z.post[e];
            else{
                fill(tr+s,tr+e,s);
                after(origin,e);
            }
        }
        if(weight){
            fill(tr+s,tr+r+1,s);
            Piece a{};a.weight=weight;
            copy_n(tr+z.b+1,6,a.at);
            right[origin].push_back(a);
        }
    }
    int cost(int id){
        auto t=odd+id*5;
        for(int j=0;j<t[4];j++){
            int u=t[1]-f+j,v=t[3]-f+j;
            a[j]=z.base.z[t[0]][u][tr[u]];
            b[j]=z.base.z[t[2]][v][tr[v]];
        }
        return cycle::pop(cover.solve(a,b,t[4]));
    }
    void run(){
        for(int s=z.lo;s<=z.a;s++)if(z.pre[s]){
            fill(tr+s,tr+z.a+1,s);
            before(s,s);
            W w=0;for(auto& x:left[s])w+=x.weight;
            assert(w==z.pre[s]);
        }
        for(int s=z.b-15;s<=z.b;s++)if(z.tail[s]){
            after(s,s);
            W w=0;for(auto& x:right[s])w+=x.weight;
            assert(w==z.tail[s]);
        }
        unordered_map<L,array<W,21>> leading;
        unordered_map<L,array<W,12>> trailing;
        unordered_map<L,int> cost1,cost3;
        vector<int> cuts;
        int count=0;
        for(W bits:z.marks){
            if((count++&2047)==0 && clock()>z.limit)throw 1;
            z.unpack(bits,cuts);
            int i=cuts.front(),j=cuts.back();
            cuts.push_back(z.b+1);
            for(size_t t=1;t<cuts.size();t++)fill(tr+cuts[t-1],tr+cuts[t],cuts[t-1]);
            // The first covering start and exact cuts inside the span
            // determine every internal card used by a run. Memoize on
            // precisely those bits. The two exterior keys include all
            // active starts through the seam at which they join a tail.
            auto portion=[&](int a,int b){
                int first=tr[a-f];
                int size=b-f-first+1;
                assert(size>0 && size<=48);
                return (L(bits>>(first-z.lo))&((L(1)<<size)-1)) | (L(first)<<48);
            };
            auto [it1,n1]=cost1.try_emplace(portion(61,90));
            if(n1)it1->second=cost(1);
            auto [it3,n3]=cost3.try_emplace(portion(37,62));
            if(n3)it3->second=cost(3);
            int middle=it1->second+it3->second;
            auto [it0,n0]=leading.try_emplace(portion(36,57));
            auto [it2,n2]=trailing.try_emplace(portion(91,98));
            auto& u=it0->second;
            auto& v=it2->second;
            if(n0)for(auto& x:left[i]){
                copy_n(x.at,3,tr+l);
                u[cost(0)]+=x.weight;
            }
            if(n2)for(auto& y:right[j]){
                copy_n(y.at,6,tr+z.b+1);
                v[cost(2)]+=y.weight;
            }
            for(int s=0;s<21;s++)if(u[s])for(int t=0;t<12;t++)if(v[t])hist[middle+s+t]+=u[s]*v[t];
            expanded+=left[i].size()*right[j].size();
        }
        assert(accumulate(hist,hist+86,W(0))==z.total);
    }
};
struct Full {
    rev::Path base;
    int first,last;
    W prefix[T+1]={1},suffix[T+1]={},hist[86]={},links[85]={};
    L leaves=0;
    const U* spans;
    const U* ids;
    clock_t limit;
    int nr;
    // Independent graph covering all eleven odd overlaps. A changed
    // column is a vertex, even if it occurs in several of these runs.
    int cover(W live)const{
        int forced=0;
        while(live){
            int i=Records::low(live);
            live&=live-1;
            W adj=links[i]&live;
            if(!adj)continue;
            if(!(adj&(adj-1))){live^=adj;forced++;continue;}
            return forced+min(1+cover(live),__builtin_popcountll(L(adj))+__builtin_popcountll(L(adj>>64))+cover(live^adj));
        }
        return forced;
    }
    int price(){
        W live=0;
        int offset=0;
        for(int k=0;k<nr;k++){
            const U* r=spans+5*k;
            int x[83],y[83];fill_n(x,83,-1);fill_n(y,83,-1);
            int prv[32],prev[32],u=0;
            auto connect=[&](int i,int j){
                int a=ids[offset+i],b=ids[offset+j];
                if(i==j)return;
                assert(a<85 && b<85);
                links[a]|=W(1)<<b;links[b]|=W(1)<<a;
                live|=(W(1)<<a)|(W(1)<<b);
            };
            for(int i=0;i<r[4];i++){
                int a=r[1]+i,b=r[3]+i;
                auto& l=x[base.z[r[0]][a][base.begin[a]]];
                auto& q=y[base.z[r[2]][b][base.begin[b]]];
                prv[i]=l;prev[i]=q;l=q=i;
                int left=0,right=0;
                for(int t=prv[i];t>=0;t=prv[t])left|=1<<t;
                for(int t=prev[i];t>=0;t=prev[t])right|=1<<t;
                for(u=left^right;u;u&=u-1)connect(i,__builtin_ctz(u));
            }
            offset+=r[4];
        }
        int val=cover(live);
        for(W u=live;u;u&=u-1)links[Records::low(u)]=0;
        return val;
    }
    void walk(int e,W factor){
        for(int s=max(0,e-16);s<=e-2;s++){
            if(!prefix[s] || !base.good[s][e] || !base.check(s,e))continue;
            if(s<=first){
                hist[price()]+=prefix[s]*factor;
                if((++leaves&8191)==0 && clock()>limit)throw 1;
            }else walk(s,factor);
        }
    }
    void run(){
        int h=base.h;
        suffix[h]=1;
        for(int s=0;s<h;s++)for(int e=s+1;e<=min(s+16,h);e++)
            if((e==h || e-s>=2) && base.good[s][e])prefix[e]+=prefix[s];
        for(int e=h;e>0;e--)for(int s=max(0,e-16);s<=e-(e==h?1:2);s++)
            if(base.good[s][e])suffix[s]+=suffix[e];
        assert(prefix[h]==suffix[0]);
        assert(prefix[h]==suffix[0]);
        for(int s=last-15;s<=last;s++){
            W f=0;
            for(int e=last+1;e<=min(s+16,h);e++)
                if((e==h || e-s>=2) && base.good[s][e])f+=suffix[e];
            if(f && base.check(s,last+1))walk(s,f);
        }
    }
};
void write_result(const W* values,L count,L* out){
    *out++=count;
    for(int i=0;i<=85;i++){*out++=L(values[i]);*out++=L(values[i]>>64);}
}
}
extern "C" int priced(int frame,const U* ranges,double budget,uint64_t* out){
    using namespace distribution;
    job->limit=clock()+budget*CLOCKS_PER_SEC;
    distribution::Shape v(*job,frame,ranges);
    try{v.run();}catch(int){return -1;}
    write_result(v.hist,v.expanded,out);
    return 0;
}
extern "C" int enumerated(const U* lens,const U* g,int nr,const U* spans,int ne,const U* even,
                           const U* ids,int frame,int stop,int inv,int bar,double budget,uint64_t* out){
    using namespace distribution;
    Full v;
    v.limit=clock()+budget*CLOCKS_PER_SEC;
    v.first=33-frame;v.last=104-frame;v.nr=nr;v.ids=ids;v.spans=spans;
    v.base.load(9,lens,g,even,ne,83,stop,inv,16,bar,2,82);
    try{v.run();}catch(int){return -1;}
    write_result(v.hist,v.leaves,out);
    return 0;
}
