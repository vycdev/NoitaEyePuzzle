// Adapt W704 interval-of-ordinals and raw-state traversals to full-pool
// redrawing. The frame-only unclassified bar is relaxed, then rechecked.
#define main unused_carry_main
#include "../W704/carry.cpp"
#undef main
#define ORIGINS
#include "../W704/weights.cpp"
#include <map>
#include <set>
#include <numeric>
using namespace std;

struct Results {
    long limit,hits=0;
    bool limited=false;
    int longest=0;
    U accepted=0;
    vector<U> masks;
    bool enter() {
        if(hits>=limit) {limited=true;return false;}
        hits++;return true;
    }
    void found(U chosen,U optional,int need) {
        if(need==0) {
            masks.push_back(chosen);
            if(masks.size()>200000) limited=true;
            return;
        }
        while(pop(optional)>=need && !limited) {
            U b=optional&-optional;
            optional-=b;
            found(chosen|b,optional,need-1);
        }
    }
};

struct Indexed:Search {
    Results q;
    vector<int> tape,headers;
    vector<vector<int>> delays;
    long s;
    int at(int t) {
        while(int(tape.size())<=t) {
            s=s*16807%2147483647;
            tape.push_back(int(((k-1)*s+1073741823)/2147483647));
        }
        return tape[t];
    }
    struct Options {
        vector<int> t;
        void add(int j) {
            if(find(t.begin(),t.end(),j)==t.end()) t.push_back(j);
        }
    };
    void recurse(int pos,int base,Options phases,U may,U pins) {
        if(!q.enter()) return;
        for(;pos<int(obs.size());pos++) {
            if(first[pos]) {
                for(int d:delays[pos]) {
                    phases.add(d);phases.add(d+base);
                    if(offset==2) {phases.add(d+1);phases.add(d+base+1);}
                }
            }
            int x=obs[pos],b=prev[pos];
            U bx=bit(x);
            if(!(may&bx)) continue;
            bool known=pins&bx;
            int a=high(pins&(bx-1)),z=low(pins&-bx);
            if(!known && gap(a,z,pins,may^bx)) {
                recurse(pos+1,base,phases,may^bx,pins);
                if(q.limited) return;
            }
            if(x==b) return;
            bool open=b && (may&bit(b)) && !(pins&bit(b));
            assert(!open || first[pos]);
            int bar=b && (pins&bit(b))?rank[b]:-1;
            map<int,Options> possible;
            for(int t:phases.t) {
                int i=at(t);
                q.longest=max(q.longest,1);
                if(i!=bar) possible[i].add(t+1);
                if(open || i==bar) {
                    int h=t+1;
                    while(h-t<4096 && at(h)==i) ++h;
                    if(h-t==4096) {q.limited=true;return;}
                    q.longest=max(q.longest,h-t+1);
                    possible[at(h)].add(h+1);
                }
            }
            if(known) {
                auto i=possible.find(rank[x]);
                if(i==possible.end()) return;
                phases=std::move(i->second);
                continue;
            }
            for(auto& [ord,child]:possible) {
                rank[x]=ord;
                if(gap(a,x,pins,may) && gap(x,z,pins,may))
                    recurse(pos+1,base,child,may,pins|bx);
                if(q.limited) return;
            }
            return;
        }
        U before=count;
        complete(pins,may,pins);
        U included=(pins>>1)&(bit(n)-1);
        U free=may&~pins;
        size_t start=q.masks.size();
        // Fill exactly the remaining ordinal gaps, including unseen slots.
        auto extend=[&](auto&& self,int a,U taken)->void{
            if(q.limited) return;
            if(a>n) {q.masks.push_back(included|taken);return;}
            int b=low(pins&-bit(a+1));
            int need=rank[b]-rank[a]-1;
            U candidates=free&between(a,b);
            auto add=[&](auto&& inner,U avail,int left,U v)->void{
                if(!left) {self(self,b,v);return;}
                while(pop(avail)>=left && !q.limited) {
                    U x=avail&-avail;
                    avail-=x;
                    inner(inner,avail,left-1,v|(x>>1));
                    if(q.masks.size()>200000) q.limited=true;
                }
            };
            add(add,candidates,need,taken);
        };
        extend(extend,0,0);
        if(!q.limited) assert(q.masks.size()-start==count-before);
    }
    void solve(const vector<vector<int>>& wire) {
        ++p;
        vector<int> pending;
        int panel=0;
        for(auto& row:wire) {
            // An empty row permits a new reset even though no visit occurs.
            pending.push_back(headers[panel++]);
            int b=p;
            bool head=true;
            for(int x:row) {
                delays.emplace_back();
                if(head) delays.back().swap(pending);
                obs.push_back(x+1);prev.push_back(b);first.push_back(head);
                b=x+1;head=false;
            }
        }
        s=seed;
        rank[0]=-1;rank[n+1]=k;
        for(int i=1;i<=n-k+1 && !q.limited;i++) {
            rank[i]=0;
            recurse(0,i-1,{},bit(n+1)-bit(i),bit(i)|bit(0)|bit(n+1));
        }
        q.accepted=count;
    }
};

struct Raw:Audit {
    Results q;
    set<int> starts;
    vector<int> headers;
    vector<set<int>> reset;

    // Keep an explicit set of raw PM states. Count all rejected subsets
    // by subtracting disjoint child completion weights from the parent.
    void go(int r,int pos,const set<int>& states,U weight) {
        if(!q.enter()) return;
        for(;pos<int(wire[r].size());pos++) {
            int x=wire[r][pos];
            if(slot[x]==-1) continue;
            int y=pos?wire[r][pos-1]:p;
            int old=slot[x];
            U keep=0;
            if(x!=y) {
                map<int,set<int>> children;
                for(int s:states) {
                    int next=step(s);
                    int ord=draw(next,k);
                    q.longest=max(q.longest,1);
                    if(y<0 || slot[y]!=ord) children[ord].insert(next);
                    if(y>=0 && (slot[y]==-2 || slot[y]==ord)) {
                        assert(slot[y]!=-2 || !pos);
                        int attempts=1;
                        do {
                            if(attempts==4096) {q.limited=true;return;}
                            ++attempts;
                            next=step(next);
                        } while(draw(next,k)==ord);
                        q.longest=max(q.longest,attempts);
                        children[draw(next,k)].insert(next);
                    }
                }
                for(auto& [ordinal,phases]:children) {
                    if(old>=0 && old!=ordinal) continue;
                    slot[x]=ordinal;
                    U w=old<0?ways():weight;
                    if(w && !q.limited) go(r,pos+1,phases,w);
                    keep+=w;
                }
            }
            if(old<0) {
                slot[x]=-1;
                U w=ways();
                if(w && !q.limited) go(r,pos+1,states,w);
                keep+=w;
            }
            slot[x]=old;
            assert(keep<=weight);
            fail+=weight-keep;
            return;
        }
        if(r+1<m) {
            auto pool=states;
            pool.insert(reset[r+1].begin(),reset[r+1].end());
            go(r+1,0,pool,weight);
        } else {
            pass+=weight;
            auto last=q.masks.size();
            U placed=0;
            for(int i=0;i<n;++i) if(slot[i]>=0) placed|=bit(i);
            // Reconstruct unseen labels by a slot scan, checking each gap.
            auto fill=[&](auto&& self,int i,int rank,U add)->void{
                if(q.limited) return;
                if(i==n) {
                    if(rank==k) q.found(placed|add,0,0);
                    return;
                }
                if(slot[i]>=0) {
                    if(slot[i]==rank) self(self,i+1,rank+1,add);
                } else {
                    self(self,i+1,rank,add);
                    if(slot[i]==-2 && rank<k) self(self,i+1,rank+1,add|bit(i));
                }
            };
            fill(fill,0,0,0);
            if(!q.limited) assert(q.masks.size()-last==weight);
        }
    }
    void solve() {
        int state=seed;
        for(int i=0;i<=n-k && !q.limited;i++) {
            starts={seed,state};
            if(off==2) {starts.insert(step(seed));starts.insert(step(state));}
            slot.fill(-2);
            fill_n(slot.begin(),i,-1);
            slot[i]=0;slot[n]=k;
            reset.assign(m,{});
            for(int j=0;j<m;j++) for(int v:starts) {
                for(int t=0;t<headers[j];t++) v=step(v);
                reset[j].insert(v);
            }
            go(0,0,reset[0],ways());
            state=step(state);
        }
        if(!q.limited) assert(pass+fail==binom[n][k]);
        q.accepted=pass;
    }
};

int main() {
    ios::sync_with_stdio(false);
    for(int i=0;i<=83;++i) {
        choose[i][i]=choose[i][0]=1;
        for(int j=1;j<i;j++) choose[i][j]=choose[i-1][j-1]+choose[i-1][j];
        for(int j=0;j<=i;j++) binom[i][j]=choose[i][j];
    }
    int mode,n,m,p,s,orig,lo,hi;
    long budget;
    while(cin>>mode>>n>>m>>p>>s>>orig>>lo>>hi>>budget) {
        assert(n<=83 && m>0 && lo>=2 && hi<=n);
        vector<int> headers(m,0);
        if(mode>=2) {
            for(int& h:headers) {cin>>h;assert(h>=0 && h<83);}
            mode-=2;
        }
        vector<vector<int>> wire(m);
        for(auto& r:wire) {
            int k;cin>>k;
            r.resize(k);
            for(int& x:r) cin>>x;
        }
        for(int k=lo;k<=hi;++k) {
            Results q;
            if(mode==0) {
                Indexed a;
                a.n=n;a.m=m;a.p=p;a.seed=s;a.offset=orig;a.k=k;
                a.q.limit=budget;a.headers=headers;
                a.solve(wire);q=std::move(a.q);
            } else {
                Raw b;
                b.n=n;b.m=m;b.p=p;b.seed=s;b.off=orig;b.k=k;b.wire=wire;
                b.q.limit=budget;b.headers=headers;
                b.solve();q=std::move(b.q);
            }
            if(!q.limited) {
                sort(q.masks.begin(),q.masks.end());
                assert(unique(q.masks.begin(),q.masks.end())==q.masks.end());
                assert(q.accepted==q.masks.size());
            }
            cout<<k<<" "<<q.limited<<" "<<q.hits<<" "<<q.longest;
            if(!q.limited) for(auto v:q.masks) cout<<" "<<dec(v);
            cout<<"\n";
            budget-=q.hits;
        }
        cout.flush();
    }
}
