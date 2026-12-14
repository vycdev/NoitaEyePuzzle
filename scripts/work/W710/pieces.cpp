#include <algorithm>
#include <cassert>
#include <cstdint>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <array>
using namespace std;
using B=uint8_t;
using M=uint64_t;
using Words=vector<M>;
using Index=unordered_map<M,Words>;

struct Span {
    int pos,len;
    M mask;
    unordered_set<M> ok;
    Span(int s,int k):pos(s),len(k),mask(((M(1)<<k)-1)<<s){}
    // Prefix of a permitted occurrence set is always permitted in one interval.
    vector<int> local(const B* text,int n)const{
        vector<int> rows;
        for(int i=0;i+len<=n;i++){
            M visits[30]={};
            int j=0;
            for(;j<len;j++){
                M& v=visits[text[i+j]];
                if(v && !ok.count(v|(M(1)<<(pos+j)))) break;
                v|=M(1)<<(pos+j);
            }
            if(j==len) rows.push_back(i);
        }
        return rows;
    }
    void list(const B* text,int i,M *visits)const{
        for(int j=0;j<len;j++) visits[text[i+j]]|=M(1)<<(pos+j);
    }
};
extern "C" int64_t blocks(const B* text,int n,const M* v,int nv,int a,int h,int b,int k,int64_t* stats){
    Span large(a,h),small(b,k);
    if(k>h) swap(large,small);
    assert(!(large.mask&small.mask));
    unordered_map<M,unordered_set<M>> relation;
    for(int i=0;i<nv;i++){
        M x=v[i]&large.mask,y=v[i]&small.mask;
        large.ok.insert(x); small.ok.insert(y);
        relation[y].insert(x);
    }
    auto l=large.local(text,n);
    stats[0]=l.size();
    if(l.empty()){stats[1]=-1; return 0;}
    auto r=small.local(text,n);
    stats[1]=r.size();
    if(r.empty()) return 0;
    int words=(l.size()+63)/64;
    Index index[30],legal[30];
    for(size_t j=0;j<l.size();j++){
        M visits[30]={};
        large.list(text,l[j],visits);
        for(int c=0;c<30;c++){
            auto& bits=index[c][visits[c]];
            if(bits.empty()) bits.resize(words);
            bits[j/64]|=M(1)<<(j%64);
        }
    }
    for(int c=0;c<30;c++) for(auto& row:relation){
        M s=row.first;
        auto& accept=legal[c][s];
        accept.resize(words);
        for(M alt:row.second){
            auto it=index[c].find(alt);
            if(it!=index[c].end()) for(int i=0;i<words;i++) accept[i]|=it->second[i];
        }
    }
    int64_t count=0;
    Words live(words);
    for(int off:r){
        M visits[30]={};
        small.list(text,off,visits);
        fill(live.begin(),live.end(),~M(0));
        for(int c=29;c>=0;c--){
            auto& bits=legal[c].at(visits[c]);
            M alive=0;
            for(int j=0;j<words;j++) alive|=(live[j]&=bits[j]);
            if(!alive) break;
        }
        for(M m:live) count+=__builtin_popcountll(m);
    }
    return count;
}
