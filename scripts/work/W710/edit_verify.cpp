// Reverse incidence check. For each edit script of cost <=2 and physical
// visit mask, pull the mask back onto source indices and add the ignored
// source indices. Index the scripts by every subset of this pullback.
#include <cstdint>
#include <vector>
#include <array>
#include <unordered_map>
#include <unordered_set>
#include <algorithm>
#include <cassert>
using namespace std;
using B=uint8_t;
using M=uint64_t;
struct Script {
    M place[32]={}; // source bit, zero if no match proposed at this time
    M free=0;        // book deletion or substitution
    int cost=0;
};
struct Layouts {
    vector<Script> group[35];
    void layout(int t,int i,Script path){
        if(t==32) group[i].push_back(path);
        if(t<32){
            auto next=path;
            next.place[t]=M(1)<<i;
            layout(t+1,i+1,next);
        }
        if(path.cost==2) return;
        path.cost++;
        if(t<32) layout(t+1,i,path);
        path.free|=M(1)<<i;
        layout(t,i+1,path);
        if(t<32) layout(t+1,i+1,path);
    }
};
extern "C" int inverse_audit(const M *v,int m,const B *src,int n,B* results){
    Layouts all;
    all.layout(0,0,Script());
    fill(results,results+n+1,3);
    int total=0;
    for(int k=30;k<=34;k++){
        auto& scripts=all.group[k];
        sort(scripts.begin(),scripts.end(),[](auto& a,auto& b){return a.cost<b.cost;});
        int count=scripts.size(),words=(count+63)/64;
        total+=count;
        unordered_map<M,vector<M>> index;
        for(int j=0;j<count;j++){
            auto& e=scripts[j];
            for(int q=0;q<m;q++){
                M y=e.free;
                for(M w=v[q];w;w&=w-1) y|=e.place[__builtin_ctzll(w)];
                for(M s=y;s;s=(s-1)&y){
                    auto& row=index[s];
                    if(row.empty()) row.resize(words,0);
                    row[j/64]|=M(1)<<(j%64);
                }
            }
        }
        vector<M> live(words);
        for(int i=0;i+k<=n;i++){
            M letters[30]={};
            for(int j=0;j<k;j++) letters[src[i+j]]|=M(1)<<j;
            // Smallest upper bound on the number of hits first.
            auto first=max_element(letters,letters+30,[](M a,M b){
                return __builtin_popcountll(a)<__builtin_popcountll(b);
            });
            auto it=index.find(*first);
            if(it==index.end()) continue;
            live=it->second;
            *first=0;
            bool ok=true;
            for(M s:letters) if(s && (s&(s-1))){
                auto p=index.find(s);
                if(p==index.end()){ok=false;break;}
                M left=0;
                for(int h=0;h<words;h++) left|=(live[h]&=p->second[h]);
                if(!left){ok=false;break;}
            }
            if(!ok) continue;
            for(int h=0;h<words;h++) if(live[h]){
                results[i]=min<int>(results[i],scripts[64*h+__builtin_ctzll(live[h])].cost);
                break;
            }
        }
    }
    return total;
}
// At an inexpensive boundary, independently check the opposite word by
// explicitly branching on each edit. A match can extend only a subset of a
// legal physical tape. Substitutions, insertions and deletions supply no match.
struct Exact {
    unordered_set<M> subsets;
    M seen[30]={};
    void prepare(const M *v,int m){
        for(int j=0;j<m;j++) for(M s=v[j];s;s=(s-1)&v[j]) subsets.insert(s);
    }
    bool can(const B* p,int n,int t,int rem){
        if(t==32) return true;
        if(t+n+rem<32) return false;
        if(n){
            M& s=seen[*p];
            M flag=M(1)<<t;
            if(!s || subsets.count(s|flag)){
                s|=flag;
                bool ok=can(p+1,n-1,t+1,rem);
                s^=flag;
                if(ok) return true;
            }
        }
        if(!rem) return false;
        if(n && (can(p+1,n-1,t+1,rem-1) || can(p+1,n-1,t,rem-1))) return true;
        return can(p,n,t+1,rem-1);
    }
};
extern "C" void extend_audit(const M* v,int m,const B* text,int n,const B* opposite,B* scores){
    Exact e;
    e.prepare(v,m);
    for(int i=0;i<=n;i++) if(opposite[n-i]<=2 && scores[i]==3){
        int k=3;
        while(k+opposite[n-i]<=5 && !e.can(text+i,n-i,0,k)) k++;
        scores[i]=k;
    }
}
