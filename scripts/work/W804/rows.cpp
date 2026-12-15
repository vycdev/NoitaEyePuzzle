// Difference domains mod m. The proof is one split index per internal
// node in preorder, and a 0 for each contradiction. No stored assignments.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <vector>
using namespace std;
using U = uint32_t;
constexpr int N=256;
using Domains = array<U,N>;
inline int low(U mask){ return __builtin_ctz(mask); }
inline int size_of(U mask){ return __builtin_popcount(mask); }
#ifdef FAST
#include <map>
#include <cmath>
#include "fast.h"
#endif
struct Cap{};
double now(){return double(clock())/CLOCKS_PER_SEC;}
struct Budget {
    double end;
    long long nodes=0;
    void tick(){
        if((++nodes & 1023)==1 && now() >= end) throw Cap{};
    }
};
struct Edge{int u,v; U mask;};
#ifdef JOINT
#include "joint.h"
#endif
struct Search {
    struct Arc{int to; U diff;
#ifdef FAST
        const Support *table=nullptr;
#endif
    };
#ifdef FAST
    map<U,Support> tables;
    int score[N]{};
#endif
    int n,m;
    U full;
    vector<Arc> next[N];
    vector<uint16_t> proof;
    vector<int> roots;
    Domains answer{};
    Budget budget;
    U roll(U a,int k) const {return ((a<<k)|(a>>(m-k)))&full;}
    void setup(const vector<Edge>& edges){
        full=(1u<<m)-1;
        for(auto e: edges){
            U neg=0;
            for(U b=e.mask;b;b&=b-1)neg|=1u<<((m-low(b))%m);
            next[e.u].push_back({e.v,neg});
            next[e.v].push_back({e.u,e.mask});
        }
#ifdef FAST
        // Reward an anchor reaching several short differences.
        for(int i=0;i<n;i++)for(auto& arc:next[i]){
            if(!tables.count(arc.diff)){
                U singleton[32]{};
                for(int j=0;j<m;j++)singleton[j]=roll(arc.diff,j);
                tables[arc.diff].fill(singleton);
            }
            arc.table=&tables.at(arc.diff);
            score[i]+=600/size_of(arc.diff);
        }
        int strength[N]{};
        for(int i=0;i<n;i++)for(auto& a:next[i])
            strength[i]+=(score[a.to]+score[i])/size_of(a.diff);
#endif
        // Pin a well-connected predecessor per component by translation.
        bool done[N]{};
        for(;;){
            int root=-1;
            for(auto e:edges) if(!done[e.u] && (root<0 ||
#ifdef FAST
                    strength[e.u]>strength[root]
#else
                    next[e.u].size()>next[root].size()
#endif
                )) root=e.u;
            if(root<0)break;
            roots.push_back(root);
            vector<int> q{root};
            done[root]=true;
            for(size_t i=0;i<q.size();i++)for(auto a:next[q[i]])if(!done[a.to]){
                done[a.to]=true; q.push_back(a.to);
            }
        }
        for(int i=0;i<n;i++)sort(next[i].begin(),next[i].end(),[](Arc a,Arc b){
            return size_of(a.diff)<size_of(b.diff);
        });
    }
#ifdef ANCHOR
#include "anchor.h"
#endif
    bool visit(Domains& d,int start=-1){
        budget.tick();
        if(proof.size()>100000000)throw Cap{};
        int stack[N],top=0;
        bool pending[N]{};
        if(start<0){
            for(int i:roots){d[i]=1; stack[top++]=i; pending[i]=true;}
        }else{stack[top++]=start; pending[start]=true;}
        while(top){
            int i=stack[--top]; pending[i]=false;
            int w=size_of(d[i]);
            for(auto a:next[i]){
                // If two sets have sizes summing to more than m, every
                // translation has support.
                if(w+size_of(a.diff)>m)continue;
#ifdef FAST
                U old=d[a.to];
                U possible=a.table->image(d[i]);
#else
                U possible=0, b=d[i], l=a.diff;
                if(size_of(l)<w)swap(b,l);
                U old=d[a.to];
                for(;b;b&=b-1){
                    possible |= roll(l,low(b));
                    if(!(old&~possible))break;
                }
#endif
                U keep=old&possible;
                if(!keep){proof.push_back(0);return false;}
                if(keep!=old){
                    d[a.to]=keep;
                    if(!pending[a.to]){stack[top++]=a.to; pending[a.to]=true;}
                }
            }
        }
#ifdef JOINT
        int target=bundle.candidate(d,m,full);
        if(target<0){proof.push_back(0);return false;}
#endif
        int best=-1,count=m+1;
#ifdef FAST
        int priority=-1;
#endif
        for(int i=0;i<n;i++)if(!next[i].empty()){
#ifdef JOINT
            if(i>=bundle.ng)continue;
#endif
            int w=size_of(d[i]);
#ifdef FAST
            if(w>1 && w<=count){
                int weight=score[i];
                for(auto& a:next[i]){
                    int z=size_of(d[a.to]);
                    if(z>1)weight+=2000/z;
                }
                if(w<count || weight>priority){
                    priority=weight;count=w;best=i;
                }
            }
#else
            if(w>1 && (w<count || (w==count && next[i].size()>next[best].size()))){
                count=w; best=i;
            }
#endif
        }
        if(best<0){
            answer=d;
#ifdef JOINT
            bundle.complete(answer,target,m);
#endif
            return true;
        }
#ifdef ANCHOR
        if(trial){
            work+=log(double(count));
            U b=d[best];
            for(int j=draw()%count;j;j--)b&=b-1;
            d[best]=b&-b;
            return visit(d,best);
        }
#endif
        proof.push_back(best+1);
        for(U b=d[best];b;b&=b-1){
            auto child=d; child[best]=b&-b;
            if(visit(child,best))return true;
        }
        return false;
    }
};
// Independent proof interpreter. Values denote -H and +k. For each
// surviving recipient value check a list of compatible source values.
// A leaf needs an empty set. A split consumes exactly one child per
// remaining value, ordered by the original (positive H, negative k) sign.
struct Checker {
#ifdef FAST
    // Independent six-way union. Build the support of each target
    // value by testing its entire row against a block of sources.
    struct CheckTable {
        U keep[6][32];
        void fill(const U *allowed,int m){
            for(int i=0;i<6;i++)for(U s=0;s<32;s++){
                U out=0;
                for(int k=0;k<m;k++)if(allowed[k]&(s<<(5*i)))out|=1u<<k;
                keep[i][s]=out;
            }
        }
        U image(U z) const {
            U out=0;
            for(int i=0;i<6;i++,z>>=5)out|=keep[i][z&31];
            return out;
        }
    };
#endif
    struct Rule{int j; U allowed[31]{};
#ifdef FAST
        const CheckTable *ptr=nullptr;
#endif
    };
#ifdef FAST
    map<U,CheckTable> tables;
    void build(Rule& r){
        U pattern=r.allowed[0];
        if(!tables.count(pattern)){
            tables[pattern].fill(r.allowed,m);
        }
        r.ptr=&tables.at(pattern);
    }
#endif
    vector<Rule> links[N];
    vector<uint16_t> const& proof;
    Budget budget;
    int m,n;
    size_t cursor=0;
    explicit Checker(const vector<uint16_t>& data):proof(data),budget{},m(0),n(0){}
    void init(const vector<Edge>& edges,const vector<int>& roots){
        int label[N];
        for(int i=0;i<n;i++)label[i]=i;
        for(auto e:edges){
            Rule left{e.u},right{e.v};
            for(int h=0;h<m;h++)for(int k=0;k<m;k++)if((e.mask>>((k-h+m)%m))&1){
                left.allowed[h]|=1u<<k;
                right.allowed[k]|=1u<<h;
            }
#ifdef FAST
            build(left);build(right);
#endif
            links[e.v].push_back(left);links[e.u].push_back(right);
            int x=label[e.u],y=label[e.v];
            for(int i=0;i<n;i++)if(label[i]==x)label[i]=y;
        }
        bool pinned[N]{};
        for(auto i:roots){
            assert(i>=0 && i<n && !pinned[label[i]]);
            pinned[label[i]]=true;
        }
    }
    void read(Domains &d,int split=-1){
        budget.tick();
        assert(cursor<proof.size());
        int branch=int(proof[cursor++])-1;
        bool queued[N]{};
        int q[N],head=0,tail=0;
        auto put=[&](int i){if(!queued[i]){queued[i]=true;q[(tail++)%N]=i;}};
        if(split<0){for(int i=n;i--;)put(i);}
        else put(split);
        while(head<tail){
            int i=q[(head++)%N];queued[i]=false;
            for(auto& rule:links[i]){
                int j=rule.j; U left=d[j];
#ifdef FAST
                left&=rule.ptr->image(d[i]);
#else
                for(U b=d[j];b;b&=b-1)if(!(d[i]&rule.allowed[low(b)]))left^=b&-b;
#endif
                if(left!=d[j]){
                    if(!left){assert(branch==-1);return;}
                    d[j]=left; put(j);
                }
            }
        }
#ifdef JOINT
        if(branch==-1){
            assert(!bundle.possible(d,m));
            return;
        }
#endif
        assert(branch>=0 && branch<n && size_of(d[branch])>=2);
        for(int i=0;i<m;i++){
            U bit=1u<<((m-i)%m);
            if(!(bit&d[branch]))continue;
            Domains child=d;child[branch]=bit;
            read(child,branch);
        }
    }
};

int main(){
    int m,n,q;double a,b;
    while(scanf("%d%d%d%lf%lf",&m,&n,&q,&a,&b)==5){
        assert(m>=2 && m<=30 && n<=N);
        vector<Edge> edges(q),reverse(q);
        for(auto p:{&edges,&reverse})for(auto& e:*p){
            int ok=scanf("%d%d%u",&e.u,&e.v,&e.mask);
            assert(ok==3 && e.u>=0 && e.v<n && e.u<e.v && e.mask && (e.mask>>m)==0);
        }
#ifdef JOINT
        bundle.read(m,n);
        for(auto e:edges)assert(e.u<bundle.ng && e.v>=bundle.ng);
#endif
        double t=now();
        Search s{};s.m=m;s.n=n;s.budget.end=t+a;
        int result=-1; double mid=t;
        Checker check(s.proof);
        try{
            s.setup(edges);
#ifdef ANCHOR
            s.select_anchor();
#endif
            Domains d;d.fill(s.full);
            bool sat=s.visit(d);
            mid=now();
            if(mid>t+a)throw Cap{};
            check.budget.end=mid+b;check.m=m;check.n=n;
            if(!sat){
                check.init(reverse,s.roots);
                Domains vals;vals.fill((1u<<m)-1);
                for(auto i:s.roots)vals[i]=1;
                check.read(vals);
                assert(check.cursor==s.proof.size());
            }
            if(now()<=mid+b)result=sat?1:0;
        }catch(Cap&){if(!check.budget.end)mid=now();}
        printf("%d %lld %lld %.7f %.7f %zu",result,s.budget.nodes,check.budget.nodes,mid-t,now()-mid,s.roots.size());
        if(result==1)for(int i=0;i<n;i++)printf(" %d",low(s.answer[i]));
        puts("");
#ifdef PRINTPROOF
        if(result==0){
            for(int i:s.roots)printf("%d ",i);
            putchar(':');
            for(auto code:s.proof){
                if(!code)putchar('.');
                else printf("%d,",code-1);
            }
            puts("");
        }
#endif
        fflush(stdout);
    }
}
