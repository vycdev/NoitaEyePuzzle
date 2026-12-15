// Follow-up 4, A. Reuse A's cycle positions and elimination cache.
#include "power.cpp"
struct Boundary: Search {
    using Search::Search;
    int total[64]{};
    void suffix(const U *t) {
        prepare(t);
        Vec remaining{};
        for(int i=N-1;i>=0;--i) {
            if(text[i]==a-1) remaining.fill(0);
            else remaining[text[i]]=(remaining[text[i]]+1)%f.mod;
            sum[i]=remaining;
        }
        for(int i=0;i<N;++i) if(int k=prev[i];k>=0) {
            for(int j=0;j<a-1;++j)
                delta[i][j]=(sum[i][j]+f.mod-sum[k][j])%f.mod;
        }
    }
    int check(int l,uint64_t skipped) {
        if(((++stats[0])&65535)==0 && double(clock())/CLOCKS_PER_SEC>end) throw Deadline{};
        int last=stop[l];
        if(last==N) return N;
        int bound=last+1,far=last;
        auto &pos=loc[l];
        for(int i=l;i<=last;++i){
            slot[i]=pos[i];
            if(prev[i]>=0 && f.origin[slot[i]]!=f.origin[slot[prev[i]]]){
                stats[1]++;
                return last;
            }
        }
        bool fresh=prev[last]<0;
        int v=pos[last],stride=fresh?1:f.len[v], low=fresh?0:(f.at[v]-f.at[space]+stride)%stride;
        int mark=cache.h;
        int group=lcm<int>(f.len[v],f.big);
        int diff=bound;
        while(diff<N && group%f.len[pos[diff]]==0) ++diff;
        for(int base=low;base<group;base+=stride){
            bool ok=true;
            uint64_t absent=skipped;
            for(int i=l;i<last;i++){
                total[i]=base;
                int k=prev[i];
                if(k<0) continue;
                if(f.len[pos[i]]==f.big) {
                    int rhs=(f.at[slot[k]]-total[k])-(f.at[pos[i]]-base)+2*f.order;
                    if(!cache.add(i,absent,delta[i],rhs)) {ok=false;stats[2]++;break;}
                } else absent|=uint64_t(1)<<i;
            }
            if(ok){
                if(bound==N) return N;
                if(fresh){
                    int y=v;
                    for(int i=0;i<base%f.len[v];i++) y=f.back[y];
                    space=y;
                }
                int root=cache.h;
                auto &next=loc[bound];
                for(int d=base;d<f.order;d+=group){
                    for(int i=bound;i<N;i++) next[i]=f.move[d][pos[i]];
                    int h=check(bound,absent);
                    if(h==N) return N;
                    far=max(far,h);
                    cache.undo(root);
                    if(h<diff) break;
                }
            }
            cache.undo(mark);
        }
        return far;
    }
};
extern "C" int word_a(const U *b,const U *s,const U *q,int n,int a,const U *book,const int *starts,
                       int size,const U *wire,int N,U *out,uint64_t *stats,double left,int){
    Frame f(n,b,s,q);
    Boundary w(f,a,N,stats,double(clock())/CLOCKS_PER_SEC+left);
    for(int i=0;i<N;i++) w.loc[0][i]=f.start[wire[i]];
    try {
        for(int j=0;j<size;++j) {
            w.suffix(book+starts[j]);
            out[j]=w.check(0,0)==N;
            w.cache.undo(0);
        }
    } catch (Deadline &) {return -1;}
    return f.mod;
}
