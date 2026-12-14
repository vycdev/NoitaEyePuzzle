// Second F traversal: from the last possible start down. Retain the
// chronological suffix, insert one proposal per step and enumerate every
// changed graph. This search uses sets of independent color classes.
#define W727_CORE_ONLY
#include "separate.cpp"

struct ClassSearch {
    const Graph& g;
    int k,budget;
    B seed=0,group[83]{};
    int painted[83]{};
    vector<uint8_t> log;
    ClassSearch(const Graph& g,int k,int budget):g(g),k(k),budget(budget){}
    Verdict assign(B todo,int used){
        if(!todo) return yes;
        if(int(log.size())>=budget) return unknown;
        int target=-1,score=-1;
        B choices=0;
        for(B left=todo;left;left&=left-1){
            int x=low(left);
            B allowed=0;
            for(int j=0;j<used;++j) if(!(g[x]&group[j])) allowed|=bit(j);
            int rank=(used-pop(allowed))*128+pop(g[x]&todo);
            if(rank>=score){score=rank; target=x; choices=allowed;}
        }
        log.push_back(target);
        if(used<k) choices|=bit(used);
        while(choices){
            int i=low(choices);
            group[i]|=bit(target);
            auto ans=assign(todo^bit(target),max(used,i+1));
            if(ans!=no) return ans;
            group[i]^=bit(target);
            choices&=choices-1;
        }
        return no;
    }
    Verdict solve(){
        B left=bit(n)-1;
        while(true){
            int highest=0,worst=-1;
            for(B set=left;set;set&=set-1){
                int x=low(set);
                int missing=pop(left&~(g[x]|bit(x)));
                if(missing>highest){highest=missing;worst=x;}
            }
            if(!highest) break;
            left^=bit(worst);
        }
        seed=left;
        if(pop(seed)>k) return no;
        int used=0;
        for(B m=seed;m;m&=m-1) group[used++]=bit(low(m));
        auto ans=assign((bit(n)-1)^left,used);
        if(ans==yes){
            B check=0;
            for(int i=0;i<k;++i){
                assert(!(check&group[i]));
                check|=group[i];
                for(B m=group[i];m;m&=m-1){
                    int y=low(m);
                    assert(!(g[y]&group[i]));
                    painted[y]=i;
                }
            }
            assert(check==bit(n)-1);
        }
        return ans;
    }
};

#ifndef W727_CLASS_ONLY
void summarize(const vector<Verdict>& v){
    cout<<" "<<v[0];
    for(auto decision:{yes,no,unknown}) cout<<" "<<count(v.begin()+1,v.end(),decision);
}

int main(){
    ios::sync_with_stdio(false);
    int size,num,limit,width;
    while(cin>>n>>size>>num>>limit>>width){
        if(n<83) cache.clear();
        Word tape(size),ks(width);
        for(auto& x:tape) cin>>x;
        for(auto& x:ks) cin>>x;
        vector<vector<Verdict>> joint(width,vector<Verdict>(limit,yes));
        stats={};
        for(int p=0;p<num;++p){
            int bar,len;cin>>bar>>len;
            Word word(len);
            for(auto& x:word) cin>>x;
            vector<vector<Verdict>> matrix(width,vector<Verdict>(limit));
            Graph g{};
            int first=word[0],root=limit-1;
            while(root<size && tape[root]!=first) ++root;
            assert(root<size);
            vector<Verdict> live(width);
            vector<array<int,83>> witnesses(width);
            // Change the suffix whenever the leading target occurs.
            for(int i=root;i>=0;--i){
                bool changed=false;
                if(tape[i]==first){
                    if(double(clock())/CLOCKS_PER_SEC>=1150) return 3;
                    ++stats.intervals;
                    root=i;
                    g.fill(0);
                    int j=i+1;
                    for(int t=1;t<len;++t){
                        int a=j,x=word[t];
                        while(j<size && tape[j]!=x){
                            int y=tape[j++];
                            if(y!=word[t-1]){
                                g[y]|=bit(x);
                                g[x]|=bit(y);
                            }
                        }
                        assert(j<size && j-a<WAIT);
                        ++j;
                    }
                    fill(live.begin(),live.end(),unset);
                    changed=true;
                }else if(tape[i]!=bar && !(g[first]&bit(tape[i]))){
                    int y=tape[i];
                    g[first]|=bit(y);
                    g[y]|=bit(first);
                    changed=true;
                    for(int w=0;w<width;++w) if(live[w]==yes && witnesses[w][first]==witnesses[w][y])
                        live[w]=unset;
                }
                if(i>=limit) continue;
                assert(root-i<WAIT);
                ++stats.nesting;
                for(int w=0;w<width;++w){
                    if(live[w]==unset){
                        // No need to cache all easy certificates. Shared
                        // budgets for repeated nontrivial graphs are tracked.
                        int k=ks[w];
                        auto found=cache.find(g);
                        if(found!=cache.end() && found->second.state[k]==no){
                            live[w]=no;
                            ++stats.reuse;
                        }else{
                            int prior=found==cache.end()?0:found->second.nodes;
                            ClassSearch solver(g,k,CAP-prior);
                            auto ans=solver.solve();
                            if(!solver.log.empty() || prior){
                                auto& rec=cache[g];
                                rec.nodes+=solver.log.size();
                                rec.state[k]=ans;
                                stats.peak=max(stats.peak,U(rec.nodes));
                                stats.branches+=solver.log.size();
                            }
                            if(ans==no){
                                Checker{g,solver.log,k}.check(solver.seed);
                                if(solver.log.empty()) ++stats.clique;else ++stats.cover;
                            }else if(ans==yes){
                                ++stats.witness;
                                // A yes stays valid when prepending a
                                // proposal only if its edge passes too.
                                copy(solver.painted,solver.painted+n,witnesses[w].begin());
                                int j=i,prev=bar;
                                for(int x:word){
                                    while(tape[j]==prev || solver.painted[tape[j]]!=solver.painted[x]) ++j;
                                    assert(tape[j]==x);
                                    ++j;
                                    prev=x;
                                }
                            }else ++stats.caps;
                            live[w]=ans;
                        }
                    }else if(changed) ++stats.reuse;
                    matrix[w][i]=live[w];
                    if(live[w]==no || (live[w]==unknown && joint[w][i]!=no))
                        joint[w][i]=live[w];
                }
            }
            for(auto& v:matrix) summarize(v);
        }
        for(auto& v:joint) summarize(v);
        cout<<" "<<stats.clique<<" "<<stats.cover<<" "<<stats.witness<<" "<<stats.caps
            <<" "<<stats.reuse<<" "<<stats.branches<<" "<<stats.peak<<" "<<stats.intervals
            <<" "<<stats.nesting<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
}
#endif
