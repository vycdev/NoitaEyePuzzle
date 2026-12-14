// G: independent full pair product. First try a quick clique, then
// certify the group graph or expand it. Compile with -DRETURN for replay.
#define W727_CLASS_ONLY
#include "reverse.cpp"
#include <map>
#ifdef RETURN
using Solver=ClassSearch;
#else
using Solver=Search;
#endif

struct Root {Graph g; int stream,cursor;};
struct Bundle {
    Graph forced{};
    vector<Root> members;
    void append(const Root& r){
        if(members.empty()) forced=r.g;
        else for(int i=0;i<n;++i) forced[i]&=r.g[i];
        members.push_back(r);
    }
};
vector<Tape> tapes;
vector<Word> words;
vector<vector<Bundle>> groups;
int k,depth;

Root follow(int stream,int pane,int root,int& stop){
    auto& t=tapes[stream];
    auto& word=words[pane];
    Root out{{},stream,root+1};
    int j=root+1;
    for(int u=1;u<int(word.size());++u){
        int x=word[u], prev=word[u-1];
#ifdef RETURN
        int start=j;
        while(j<int(t.v.size()) && t.v[j]!=x){
            int y=t.v[j++];
            if(y!=prev){
                out.g[x]|=bit(y);
                out.g[y]|=bit(x);
            }
        }
        assert(j<int(t.v.size()) && j-start<WAIT);
        ++j;
#else
        int h=t.hit(j,x);
        B s=t.interval(j,h,prev);
        out.g[x]|=s;
        for(B m=s;m;m&=m-1) out.g[low(m)]|=bit(x);
        j=h+1;
#endif
        if(u==depth) stop=j;
    }
    return out;
}

void replay(const Root& r,const Word& word,const int c[]){
    int i=r.cursor;
    auto& tape=tapes[r.stream].v;
    for(size_t u=1;u<word.size();++u){
        int x=word[u],start=i;
        while(i<int(tape.size()) && (tape[i]==word[u-1] || c[tape[i]]!=c[x])) ++i;
        assert(i<int(tape.size()) && i-start<WAIT && tape[i]==x);
        ++i;
    }
}

Verdict decide(const Graph& a,const Graph& b,const Root* p=nullptr,const Root* r=nullptr,int l=0,int j=0){
    // Greedy clique with direct row intersections as the certificate.
    B live=bit(n)-1, q=0;
    for(int i=0;i<=k && live;++i){
#ifdef RETURN
        int y=U(live>>64)?127-__builtin_clzll(U(live>>64)):63-__builtin_clzll(U(live));
#else
        int y=low(live);
#endif
        live &= a[y]|b[y];
        q|=bit(y);
    }
    if(pop(q)>k){
        for(B m=q;m;m&=m-1){
            int y=low(m);
            assert((q&(a[y]|b[y]))==(q^bit(y)));
        }
        return no;
    }
    Graph g{};
    for(int i=0;i<n;++i) g[i]=a[i]|b[i];
    auto found=cache.find(g);
    int prior=found==cache.end()?0:found->second.nodes;
    if(found!=cache.end() && found->second.state[k]==no) return no;
    Solver engine(g,k,CAP-prior);
    Verdict ans=engine.solve();
    if(!engine.log.empty()){
        auto& rec=cache[g];
        rec.nodes+=engine.log.size();
        stats.peak=max(stats.peak,U(rec.nodes));
        rec.state[k]=ans;
        stats.branches+=engine.log.size();
    }
    if(ans==no){
        Checker{g,engine.log,k}.check(engine.seed);
        if(!engine.log.empty()) ++stats.cover;
    }else if(ans==yes){
        for(int i=0;i<n;++i){
            assert(engine.painted[i]>=0 && engine.painted[i]<k);
            for(B m=g[i];m;m&=m-1) assert(engine.painted[i]!=engine.painted[low(m)]);
        }
        if(p){
            replay(*p,words[l],engine.painted);
            replay(*r,words[j],engine.painted);
        }
    }else ++stats.caps;
    return ans;
}

int main(){
    ios::sync_with_stdio(false);
    int panels,streams;
    while(cin>>n>>k>>depth>>panels>>streams){
        cache.clear();
        words.clear();words.resize(panels);
        groups.clear();groups.resize(panels);
        tapes.clear();tapes.resize(streams);
        for(auto& w:words){
            int m;cin>>m;
            w.resize(m);
            for(int& x:w) cin>>x;
            assert(m>depth && adjacent_find(w.begin(),w.end())==w.end());
        }
        for(int t=0;t<streams;++t){
            auto& tape=tapes[t];
            int len,cap;
            cin>>len>>cap;
            tape.v.resize(len);
            for(int& x:tape.v) cin>>x;
#ifndef RETURN
            tape.index();
#endif
            for(int p=0;p<panels;++p){
                map<int,Bundle> collected;
                for(int i=0;i<cap;++i) if(tape.v[i]==words[p][0]){
                    int endpoint=-1;
                    Root r=follow(t,p,i,endpoint);
                    assert(endpoint>=0);
                    collected[endpoint].append(r);
                }
                for(auto& item:collected) groups[p].push_back(std::move(item.second));
            }
#ifndef RETURN
            tape.table.clear();
#endif
        }
        for(int p=0;p<panels;++p) for(int r=p+1;r<panels;++r){
            U total=0,expanded=0,leaves=0,can=0,open=0;
            stats={};
            for(auto& a:groups[p]){
                if(double(clock())/CLOCKS_PER_SEC>=1150) return 3;
                for(auto& b:groups[r]){
                    total+=a.members.size()*b.members.size();
                    if(decide(a.forced,b.forced)==no) continue;
                    ++expanded;
                    for(auto& u:a.members) for(auto& v:b.members){
                        ++leaves;
                        auto ans=decide(u.g,v.g,&u,&v,p,r);
                        if(ans==yes) ++can;
                        if(ans==unknown) ++open;
                    }
                }
            }
            cout<<p<<" "<<r<<" "<<groups[p].size()<<" "<<groups[r].size()<<" "<<total
                <<" "<<expanded<<" "<<leaves<<" "<<can<<" "<<open<<" "<<stats.cover
                <<" "<<stats.caps<<" "<<stats.branches<<" "<<stats.peak<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
        }
    }
}
