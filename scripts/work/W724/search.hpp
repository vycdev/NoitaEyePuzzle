#pragma once
#include "domain.hpp"

enum Status {NO,YES,CAP,TIME};
using Choice=array<Byte,83>;
struct Bad{
    Wide used;
    Choice values;
    bool matches(const Choice& b)const{
        for(auto m=used;m;m&=m-1){
            int r=lowbit(m);
            if(values[r]!=b[r]) return false;
        }
        return true;
    }
};
struct Query{int v,t;Wide why;};
struct Search{
    const Problem& q;
    const Domains base;
    int start,branches=0,hits=0,jumps=0,limit;
    double deadline;
    deque<Bad> failures;
    Choice binding{};
    Search(const Problem& p,const Domains& d,int t,double end,int n=200000):
        q(p),base(d),start(t),limit(n),deadline(end){}
    Status reject(Wide deps,Wide& why){
        why=deps;
        if(deps){
            if(failures.size()==128) failures.pop_front();
            failures.push_back({deps,binding});
        }
        return NO;
    }
    Status solve(Wide& why){
        for(const Bad& b:failures) if(b.matches(binding)){
            hits++; why=b.used;return NO;
        }
        Domains D=base, cause{};
        for(int r=1;r<=q.a.K;r++) if(binding[r]){
            D[r]=Wide(1)<<(binding[r]-1);
            cause[r]=Wide(1)<<r;
        }
        vector<Query> pending;
        auto push=[&](int p,int t,Wide dep){
            assert(member(q.good[p],t%q.a.P));
            for(int i:q.tree.nodes[p].children)
                if(!q.good[i].empty()) pending.push_back({i,t,dep});
        };
        push(0,start,0);
        // Reasons contain exactly or conservatively the decisions used
        // to reach a request and force its current count domain.
        int pick=0;
        while(true){
            bool progress=false;
            int best=100;
            for(size_t j=0;j<pending.size();){
                auto [v,t,dep]=pending[j];
                int r=q.a.rank(q.x[v],t);
                Wide m=D[r]&q.allowed(v,t);
                if(!m) return reject(cause[r]|dep,why);
                if(m!=D[r]){D[r]=m; cause[r]|=dep;}
                if(!(m&(m-1))){
                    pending[j]=pending.back();
                    pending.pop_back();
                    push(v,t+lowbit(m),cause[r]|dep);
                    progress=true;
                }else{
                    int n=bitcount(m);
                    if(n<best){best=n;pick=r;}
                    j++;
                }
            }
            if(pending.empty()) return YES;
            if(!progress) break;
        }
        assert(pick && !binding[pick]);
        Wide deps=cause[pick], bit=Wide(1)<<pick;
        for(auto m=D[pick];m;m&=m-1){
            if(branches>=limit) return CAP;
            if((branches++&1023)==0 && cpu()>deadline) return TIME;
            binding[pick]=1+lowbit(m);
            Wide child=0;
            Status s=solve(child);
            binding[pick]=0;
            if(s!=NO) return s;
            if(!(child&bit)){jumps++;why=child;return NO;}
            deps|=child;
        }
        return reject(deps&~bit,why);
    }
    Status run(){
        if(!member(q.good[0],start%q.a.P)) return NO;
        Wide why=0;
        auto s=solve(why);
        assert(s!=NO || !why);
        return s;
    }
};
