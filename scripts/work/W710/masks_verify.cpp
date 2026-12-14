// Independent full tape enumeration. Each state can leave a wire event
// for another letter. Taking an event consumes one or two consecutive cards.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <set>
#include <cassert>
using namespace std;
using B=uint8_t;
using Bits=uint64_t;
struct Physical {
    set<Bits> found;
    B tape[83];
    int n,m;
    const B *w;
    int first;
    void search(int t,int head,Bits mask){
        found.insert(mask);
        for(int i=t;i<n;i++){
            int p=i?w[i-1]:first;
            int k=head;
            if(tape[k]==p) k=(k+1)%m;
            if(tape[k]==w[i]) search(i+1,(k+1)%m,mask|(Bits(1)<<i));
        }
    }
    void build(const B *d){
        for(int a=0;a<m;a++) for(int step=1;step<m;step++){
            // m prime in these runs.
            int slot=a;
            for(int j=0;j<m;j++){
                tape[j]=d[slot];
                slot+=step;
                if(slot>=m) slot-=m;
            }
            search(0,0,0);
        }
    }
};
extern "C" int physical(const B *d,const B *w,int n,int p,int limit,Bits *out){
    Physical model;
    model.m=83; model.n=n; model.w=w; model.first=p;
    model.build(d);
    if((int)model.found.size()<=limit) copy(model.found.begin(),model.found.end(),out);
    return model.found.size();
}
// Count hits in each admissible visit list, grouped by source letter.
// Each mask is a candidate with its own counter, updated through postings.
extern "C" void histogram(const Bits *masks,int n,const B* text,int count,int k,B* losses){
    vector<int> at[64];
    for(int j=0;j<n;j++)
        for(int i=0;i<k;i++) if(masks[j]&(Bits(1)<<i)) at[i].push_back(j);
    vector<int64_t> seen(n,-1);
    for(int i=0;i<count;i++){
        int next[64],head[30];
        fill(head,head+30,-1);
        for(int t=0;t<k;t++){
            int c=text[i+t];
            next[t]=head[c]; head[c]=t;
        }
        int loss=k;
        for(int c=0;c<30;c++){
            int h=head[c];
            if(h<0) continue;
            if(next[h]<0){--loss;continue;}
            int64_t tag=(30LL*i+c)*128;
            int64_t best=tag;
            for(int t=h;t>=0;t=next[t]){
                for(int id:at[t]){
                    seen[id]=max(seen[id],tag)+1;
                    best=max(best,seen[id]);
                }
            }
            loss-=best-tag;
        }
        assert(loss>=0);
        losses[i]=loss;
    }
}
