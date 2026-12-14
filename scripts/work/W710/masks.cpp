// Fixed-position losses. V may include extra visits at substituted positions.
#include <cstdint>
#include <vector>
#include <unordered_set>
#include <array>
#include <algorithm>
#include <cassert>
using namespace std;
using B=uint8_t;
using Set=uint64_t;
inline int take(Set &s){
    int i=__builtin_ctzll(s);
    s&=s-1;
    return i;
}
inline Set one(int t){return Set(1)<<t;}
inline int size_of(Set s){return __builtin_popcountll(s);}
struct Starts {
    int m,n;
    int position[64],earlier[64];
    unordered_set<Set> options;
    void follow(int j,int d,Set prefix){
        options.insert(prefix);
        int proposal=(position[j]+d)%m;
        for(int t=j+1;t<n;t++){
            int emit=proposal==earlier[t]?(proposal+d)%m:proposal;
            if(emit==position[t]) follow(t,d,prefix|one(t));
        }
    }
    Starts(const B* deck,int cards,const B* wire,int length,int prev):m(cards),n(length){
        int inverse[83];
        for(int j=0;j<m;j++) inverse[deck[j]]=j;
        options.insert(0);
        for(int i=0;i<n;i++){
            int p=i?wire[i-1]:prev;
            assert(p!=wire[i]);
            earlier[i]=p<0?-1:inverse[p];
            position[i]=inverse[wire[i]];
        }
        // Every possible first emission can start at its observed slot.
        // A first skip reaches exactly the same state after that emission.
        for(int i=0;i<n;i++) for(int d=1;d<m;d++) follow(i,d,one(i));
    }
};
extern "C" int list_masks(const B* deck,int cards,const B* wire,int n,int prev,int cap,Set* out){
    Starts s(deck,cards,wire,n,prev);
    if((int)s.options.size()<=cap) copy(s.options.begin(),s.options.end(),out);
    return s.options.size();
}
struct Hits {
    Set near[64]={};
    vector<Set> longer[64];
    Hits(const Set* masks,int n){
        for(int j=0;j<n;j++){
            Set v=masks[j],u=v;
            while(u){
                int t=take(u);
                near[t]|=v^one(t);
                if(size_of(v)>=3) longer[t].push_back(v);
            }
        }
        for(auto& row:longer) sort(row.begin(),row.end(),[](Set a,Set b){return size_of(a)>size_of(b);});
    }
    int loss(Set s) const {
        int n=size_of(s);
        if(n<2) return 0;
        Set remain=s;
        int best=1;
        while(size_of(remain)>best){
            int t=take(remain);
            if(!(near[t]&remain)) continue;
            best=max(best,2);
            if(n==best) return 0;
            // Each candidate is considered at its first hit.
            for(Set v:longer[t]){
                if(size_of(v)<=best) break;
                best=max(best,1+size_of(v&remain));
                if(n==best) return 0;
            }
        }
        return n-best;
    }
};
extern "C" void lower(const Set* masks,int nv,const B* text,int count,int k,B* losses){
    Hits h(masks,nv);
    for(int i=0;i<count;i++){
        Set positions[30]={};
        for(int j=0;j<k;j++) positions[text[i+j]]|=one(j);
        int loss=0;
        for(Set s:positions) loss+=h.loss(s);
        losses[i]=loss;
    }
}
