// Fresh per-visit decisions. Up to twelve clocks. Equal truncated rows may
// share a whole path. They need not make the same choices as other rows.
#include "../W798/banks.hpp"
#include <cstring>
#include <map>
#include <set>
#include <utility>
using namespace std;
using Deck=array<Byte,83>;
int weight(Wide x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Path {
    Wide in=0,out=0;
    uint64_t mask=0;
    Byte reads[34]{};
};
struct Exhausted {};
struct Check {
    int n,m,len,d,lim,route,cap;
    const Byte *b,*s,*q,*rows;
    Deck inv{},where{};
    int splits=0;
    vector<int> reps;
    vector<vector<Path>> lists;
    vector<Path> solution;
    void split(){if(splits==cap) throw Exhausted{}; splits++;}
    // Route A. Only track the positions of cards that will be read
    // again. The active exchange may be skipped if it touches neither
    // a future request nor the just-printed card.
    void forward(int t,const Byte *w,Deck pos,Path p,vector<Path>&out){
        int r=pos[w[t]],a=q[r],c=q[(r+d)%n];
        p.reads[t]=r;
        p.in|=bit(r);
        if((p.in&p.out)||weight(p.in)>lim) return;
        bool seen[83]{};
        for(int j=t+1;j<len;j++){
            if(!seen[w[j]]) pos[w[j]]=inv[pos[w[j]]];
            seen[w[j]]=true;
        }
        int z=inv[r];
        bool hit=z==a || z==c;
        for(int j=t+1;j<len;j++) hit|=pos[w[j]]==a || pos[w[j]]==c;
        if(hit) split();
        for(int k=0;k<=hit;k++){
            Path x=p;
            x.mask|=uint64_t(k)<<t;
            x.out|=bit(k && (z==a||z==c)?a^c^z:z);
            if(x.out&x.in) continue;
            if(t+1==len) {out.push_back(x);continue;}
            if(k){
                for(int v=0;v<n;v++) if(seen[v] && (pos[v]==a||pos[v]==c)) pos[v]^=a^c;
            }
            forward(t+1,w,pos,x,out);
        }
    }
    // Route B. Actually gather the live deck, trying both switches
    // at every clock. Check every ordered pair as the bank grows.
    void literal(int t,const Byte *w,const Deck&live,Path p,Byte *land,vector<Path>&out){
        int r=find(live.begin(),live.begin()+n,w[t])-live.begin();
        assert(r<n);
        p.reads[t]=r;
        p.in|=bit(r);
        if(weight(p.in)>lim) return;
        for(int i=0;i<t;i++) if(land[i]==r) return;
        Deck after{};
        for(int j=0;j<n;j++) after[j]=live[s[j]];
#ifdef LONG_PREFIX
        // Both marked destinations may be forgotten only if neither
        // endpoint is this or any later printed card in the row.
        int a=q[r],k=q[(r+d)%n];
        int variants=1+(find(w+t,w+len,after[a])!=w+len ||
                        find(w+t,w+len,after[k])!=w+len);
#else
        int variants=2;
#endif
        if(variants==2) split();
        for(int v=0;v<variants;v++){
            if(v) swap(after[q[r]],after[q[(r+d)%n]]);
            int z=find(after.begin(),after.begin()+n,w[t])-after.begin();
            bool valid=true;
            for(int j=0;j<=t;j++) if(p.reads[j]==z) valid=false;
            if(!valid) continue;
            land[t]=z;
            Path item=p;
            item.mask+=uint64_t(v)<<t;
            item.out|=bit(z);
            if(t+1==len) out.push_back(item);
            else literal(t+1,w,after,item,land,out);
        }
    }
    bool join(int depth,Wide used,Wide forbid){
        if(depth==(int)lists.size()) return true;
        int idx=route?int(lists.size())-1-depth:depth;
        bool first=true;
        for(auto &path:lists[idx]){
            if(weight(used|path.in)>lim) continue;
            if(!route){
                if((path.in&forbid)||(path.out&used)) continue;
            }else{
                bool ok=true;
                for(int j=idx+1;j<(int)lists.size();j++){
                    if((solution[j].in&path.out)||(path.in&solution[j].out)) ok=false;
                }
                if(!ok) continue;
            }
            if(!first) split();
            first=false;
            solution[idx]=path;
            if(join(depth+1,used|path.in,forbid|path.out)) return true;
        }
        return false;
    }
    bool works(){
        lists.clear(); reps.clear();
        for(int j=0;j<m;j++){
            const Byte *w=rows+12*j;
            bool dupe=false;
            for(int h:reps) if(!memcmp(w,rows+12*h,len)) dupe=true;
            if(dupe) continue;
            reps.push_back(j);
            lists.emplace_back();
            auto &out=lists.back();
            if(route){
                Byte land[12];
                Deck deck{};
                copy(b,b+n,deck.begin());
                literal(0,w,deck,Path{},land,out);
            }else forward(0,w,where,Path{},out);
            if(out.empty()) return false;
            if(out.size()>1){
                set<pair<Wide,Wide>> keep;
                size_t k=0;
                for(auto &z:out) if(keep.emplace(z.in,z.out).second) out[k++]=z;
                out.resize(k);
            }
        }
        solution.resize(reps.size());
        if(!join(0,0,0)) return false;
        // Recompute actual states and safety, even for discarded copies.
        Wide full=0;
        for(auto &z:solution) full|=z.in;
        assert(weight(full)<=lim);
        for(int h=0;h<m;h++){
            int u=0;
            while(memcmp(rows+12*h,rows+12*reps.at(u),len)) u++;
            auto &z=solution.at(u);
            Deck live{};
            copy(b,b+n,live.begin());
            for(int t=0;t<len;t++){
                int r=z.reads[t],g=rows[h*12+t];
                assert(live[r]==g && (full&bit(r)));
                auto old=live;
                for(int j=0;j<n;j++) live[j]=old[s[j]];
                if(z.mask>>t&1) swap(live[q[r]],live[q[(r+d)%n]]);
                for(int j=0;j<n;j++) if(full&bit(j)) assert(live[j]!=g);
            }
        }
        return true;
    }
};
extern "C" int visit(int n,int m,int L,int d,int lim,int route,int cap,
                     const Byte *b,const Byte *s,const Byte *q,const Byte *rows,int *count){
    Check obj{};
    obj.n=n;obj.m=m;obj.d=d;obj.lim=lim;obj.route=route;obj.cap=cap;
    obj.b=b;obj.s=s;obj.q=q;obj.rows=rows;
    for(int j=0;j<n;j++){obj.inv[s[j]]=j;obj.where[b[j]]=j;}
    int result=-1;
    try{
        for(obj.len=1;obj.len<=L;obj.len++) if(!obj.works()){result=obj.len-1;break;}
    }catch(Exhausted&){result=-2;}
    *count=obj.splits;
    return result;
}
