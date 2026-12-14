#pragma once
#include "domain.hpp"
#include <tuple>
#include <cmath>

// W760: W745's joint solver plus copy constraints. A copy pair (a,b) of
// nonterminal trie nodes requires the reader of a to equal the reader of b.
// Node cuts (key>=pairs) restrict the reader set of copy node key-pairs.
// State at node p, AFTER its count: just-used reader and next arrival
// tick shared by all requests leaving p. No advance at terminal visits.
namespace joint760 {
constexpr int B=83, pairs=B*B;
struct Row {
    int r,l,h;
    bool operator<(const Row& x)const{return tie(r,l,h)<tie(x.r,x.l,x.h);}
    bool operator==(const Row& x)const{return tie(r,l,h)==tie(x.r,x.l,x.h);}
};
using Space=vector<Row>;
inline void compact(Space& s){
    sort(s.begin(),s.end());
    int n=0;
    for(auto x:s){
        if(n && s[n-1].r==x.r && s[n-1].h+1>=x.l)
            s[n-1].h=max(s[n-1].h,x.h);
        else s[n++]=x;
    }
    s.resize(n);
}
struct Cut {int key; Wide mask;};  // key -1 is an empty relation
enum Result {impossible,exists,capped,timeout};
struct Solver{
    const Problem& q;
    int side;
    Wide all;
    vector<Space> states;
    vector<Wire> incident,watch;
    vector<Wide> domain;
    struct Save{int code; Wide prev; Space rows;};
    vector<Save> trail;
    Wire queue,queued;
    Space keepA,keepB;
    Wire path,last,firstUse,firstCount;
    vector<Cut> proof;
    double deadline;
    int splits=0,limit,depth=0,peak=0,checks=0,shrink=0;
    int restarts=0,abandoned=0;
    vector<double> pressure;
    Word seed=745;
    long long projected=0;
    // Copy constraints. cnode[2c],cnode[2c+1] are the trie nodes of pair c.
    Wire cnode;
    vector<Wire> copyOf;
    Wire cqueue,cqueued;
    long long copyRevisions=0,copyShrink=0;
    int nodeSplits=0;
    bool copyFirst=false; // Follow-up 1: split copy conflicts before pair conflicts
    Solver(const Problem& g,int l,int h,double end,int n=200000,const Wire& copyNodes={}):
      q(g),side(g.a.K),all(span(0,side)),states(q.N),incident(q.N),watch(pairs),
      domain(pairs,all),queued(q.N),path(q.N),last(q.N),firstUse(pairs),firstCount(pairs),
      deadline(end),limit(n),cnode(copyNodes),copyOf(q.N),cqueued(copyNodes.size()/2){
        assert(cnode.size()%2==0);
        for(int c=0;c<int(cnode.size())/2;c++){
            for(int v:{cnode[2*c],cnode[2*c+1]}){
                // Copies are only defined at nonterminal visits (rows exist).
                assert(v>0 && v<q.N && !q.tree.nodes[v].children.empty());
                copyOf[v].push_back(c);
            }
            assert(cnode[2*c]!=cnode[2*c+1]);
            cqueued[c]=1;cqueue.push_back(c);
        }
        states[0].push_back({0,l,h});
        // Only values with possible unrestricted continuation are generated.
        // Children see the actual reader at the preceding time, even where
        // their supporting times overlap those for a different reader.
        for(int v:q.edges){
            int p=q.parent[v];
            incident[p].push_back(v);
            incident[v].push_back(v);
            eachRun(v,[&](int a,int b,int x,int y){
                auto& w=watch[a*B+b];
                if(w.empty() || w.back()!=v) w.push_back(v);
                for(auto [i,j]:q.expand({{x,y}},v)) states[v].push_back({b,i,j});
            });
            compact(states[v]);
            assert(!states[v].empty());
            enqueue(v);
        }
    }
    template<class F> void eachRun(int v,F fn)const{
        for(auto [a,l,h]:states[q.parent[v]]){
            while(l<=h){
                int b=q.a.rank(q.x[v],l),u=l;
                while(u<h && q.a.rank(q.x[v],u+1)==b) ++u;
                fn(a,b,l,u);
                l=u+1;
            }
        }
    }
    bool has(int v,int r,int t)const{
        for(auto x:states[v]) if(x.r==r && x.l<=t && t<=x.h) return true;
        return false;
    }
    Wide choices(int v,int t,int r)const{
        Wide ans=0;
        for(auto [b,l,h]:states[v]) if(b==r && l<=t+side && h>=t)
            ans|=span(max(l-t,0),min(h-t,side));
        return ans;
    }
    void enqueue(int v){
        if(!queued[v]){queued[v]=1;queue.push_back(v);}
    }
    void update(int v,Space& keep){
        compact(keep);
        if(keep==states[v]) return;
        trail.push_back({v,0,std::move(states[v])});
        states[v].swap(keep);
        for(int i:incident[v]) enqueue(i);
        for(int c:copyOf[v]) if(!cqueued[c]){cqueued[c]=1;cqueue.push_back(c);}
    }
    Wide readersOf(int v)const{
        Wide m=0;
        for(auto& x:states[v]) m|=Wide(1)<<x.r;
        return m;
    }
    // Keep only rows whose reader is in R. Sound: a pure node restriction.
    void filter(int v,Wide R){
        Space keep;
        for(auto x:states[v]) if(R>>x.r&1) keep.push_back(x);
        if(keep.size()!=states[v].size()) update(v,keep);
    }
    bool reviseCopy(int c){
        copyRevisions++;
        int a=cnode[2*c],b=cnode[2*c+1];
        Wide R=readersOf(a)&readersOf(b);
        if(!R) return false;
        size_t before=states[a].size()+states[b].size();
        filter(a,R);filter(b,R);
        copyShrink+=before!=states[a].size()+states[b].size();
        return true;
    }
    void restrictTo(int k,Wide x){
        assert(x && !(x&~domain[k]));
        if(x==domain[k]) return;
        trail.push_back({-k-1,domain[k],{}});
        domain[k]=x;
        for(int i:watch[k]) enqueue(i);
    }
    void rollback(size_t mark){
        while(!queue.empty()){queued[queue.back()]=0;queue.pop_back();}
        while(!cqueue.empty()){cqueued[cqueue.back()]=0;cqueue.pop_back();}
        while(trail.size()>mark){
            auto& e=trail.back();
            if(e.code>=0) states[e.code]=std::move(e.rows);
            else domain[-e.code-1]=e.prev;
            trail.pop_back();
        }
    }
    bool revise(int v){
        int p=q.parent[v],only=-1;
        Wide supported=0;
        keepA.clear();keepB.clear();
        // Within these runs the ordered pair is fixed. For time intervals
        // [l,h],[i,j] all integer differences in [i-h,j-l] occur.
        eachRun(v,[&](int a,int b,int l,int h){
            int k=a*B+b;
            for(auto [r,i,j]:states[v]){
                if(r!=b || j<l || i>h+side) continue;
                Wide use=domain[k]&span(max(0,i-h),min(side,j-l));
                if(!use) continue;
                if(only<0) only=k;
                if(only!=k) only=pairs;
                supported|=use;
                while(use){
                    int f=lowbit(use),g=f+lowbit(~(use>>f))-1;
                    keepA.push_back({a,max(l,i-g),min(h,j-f)});
                    keepB.push_back({b,max(i,l+f),min(j,h+g)});
                    use&=~span(f,g);
                }
            }
        });
        projected++;
        if(!supported) return false;
        // An optional pair may never occur, so it imposes no global limit.
        if(only<pairs && domain[only]!=supported){
            restrictTo(only,supported);
            shrink++;
        }
        update(p,keepA);
        update(v,keepB);
        return true;
    }
    bool propagate(){
        while(!queue.empty() || !cqueue.empty()){
            if(queue.empty()){
                int c=cqueue.back();
                cqueue.pop_back();cqueued[c]=0;
                if(!reviseCopy(c)){
                    if(!pressure.empty())
                        for(int i:{cnode[2*c],cnode[2*c+1]}) for(int x:incident[i])
                            eachRun(x,[&](int a,int b,int,int){pressure[a*B+b]+=1;});
                    return false;
                }
                continue;
            }
            int v=queue.back();
            queue.pop_back();queued[v]=0;
            if(!revise(v)){
                if(!pressure.empty()){
                    // This is a priority, never an inference. Include
                    // nearby relations whose times interact at this node.
                    for(int i:{q.parent[v],v}) for(int x:incident[i])
                        eachRun(x,[&](int a,int b,int,int){pressure[a*B+b]+=1;});
                }
                return false;
            }
        }
        return true;
    }
    static int middle(Wide m){
        assert(m);
        int hi=(m>>64)?127-__builtin_clzll(Word(m>>64)):63-__builtin_clzll(Word(m));
        int mid=(lowbit(m)+hi)/2;
        return lowbit(m&(~Wide(0)<<mid));
    }
    int choose(Wide x){
        if(!restarts || !(x&(x-1)))return middle(x);
        seed=seed*6364136223846793005ULL+1442695040888963407ULL;
        if((seed>>62)==0)return middle(x);
        int n=(seed>>32)%bitcount(x);
        while(n--)x&=x-1;
        return lowbit(x);
    }
    // A concrete path in the tree relaxation. Reuse an earlier advance
    // wherever feasible. At a conflict choose a pair to branch on. This
    // path only proposes a cut; a failed sample never proves infeasibility.
    Cut candidate(){
        checks++;
        fill(firstUse.begin(),firstUse.end(),0);
        auto s=states[0][states[0].size()/2];
        path[0]=(s.l+s.h)/2;
        double best=-1e100;
        int key=-1;
        Wide allowed=0;
        for(int v:q.edges){
            int p=q.parent[v],t=path[p];
            int b=last[v]=q.a.rank(q.x[v],t),k=last[p]*B+b;
            Wide opt=domain[k]&choices(v,t,b);
            assert(opt);
            int u=firstUse[k];
            int f=firstCount[k];
            if(u && (opt>>f&1)){path[v]=t+f;continue;}
            int d=choose(opt);
            path[v]=t+d;
            if(!u){
                firstUse[k]=v;firstCount[k]=d;
                continue;
            }
            double score=1000*(side+2-bitcount(domain[k]))-
                      int(states[p].size()+states[q.parent[u]].size());
            if(!pressure.empty())score+=5000*pressure[k];
            if(score>best){
                best=score;key=k;allowed=domain[k];
            }
        }
        if(key<0 || copyFirst){
            // No pair conflict (or copy-first order). Check the copy equalities on this path.
            int best=-1,size=1000;
            for(int c=0;c<int(cnode.size())/2;c++){
                int a=cnode[2*c],b=cnode[2*c+1];
                if(last[a]==last[b]) continue;
                int n=bitcount(readersOf(a)&readersOf(b));
                if(n<size){size=n;best=c;}
            }
            if(best<0 && key<0) return {-1,0};
            if(best>=0){
            int a=cnode[2*best],b=cnode[2*best+1];
            int v=bitcount(readersOf(a))>=bitcount(readersOf(b))?2*best:2*best+1;
            int node=cnode[v];
            assert(bitcount(readersOf(node))>=2 && (readersOf(node)>>last[node]&1));
            return {pairs+v,Wide(1)<<last[node]};
            }
        }
        assert(bitcount(allowed)>=2);
        // Prefer the center. A binary split on this value partitions
        // complete functions including arbitrary values of unused cells.
        return {key,Wide(1)<<choose(allowed)};
    }
    Result solve(){
        if(cpu()>=deadline) return timeout;
        if(!propagate()){
            proof.push_back({-1,0});
            return impossible;
        }
        auto cut=candidate();
        if(cut.key<0) return exists;
        if(splits>=limit) return capped;
        splits++;
        bool nodeCut=cut.key>=pairs;
        int node=nodeCut?cnode[cut.key-pairs]:-1;
        auto mask=nodeCut?readersOf(node):domain[cut.key];
        assert(cut.mask && !(cut.mask&~mask) && cut.mask!=mask);
        nodeSplits+=nodeCut;
        proof.push_back(cut);
        size_t mark=trail.size();
        depth++;peak=max(peak,depth);
        for(Wide x:{cut.mask,mask^cut.mask}){
            if(nodeCut) filter(node,x);
            else restrictTo(cut.key,x);
            Result r=solve();
            if(r!=impossible) return r;
            if(!pressure.empty() && !nodeCut)pressure[cut.key]+=0.5;
            rollback(mark);
        }
        depth--;
        return impossible;
    }
    Result run(bool enhanced){
        if(!enhanced)return solve();
        pressure.assign(pairs,0);
        if(!propagate()){
            proof.push_back({-1,0});
            return impossible;
        }
        size_t mark=trail.size();
        int maximum=limit;
        for(int cost=512;;cost*=2){
            limit=min(maximum,splits+cost);
            auto result=solve();
            if(result!=capped || limit==maximum)return result;
            // Discard the whole partial proof. Only a complete tree
            // from the original root can ever earn a negative decision.
            rollback(mark);
            proof.clear();depth=0;
            restarts++;
            abandoned=splits;
            for(double& x:pressure)x=sqrt(x);
        }
    }
};
}
