// Follow-up 4, B. Schedule each space first, then its preceding letters
// in reverse order. Prefixes are sums on the reversed word.
#include "other.cpp"
namespace replay {
struct Backwards:Reader {
    using Reader::Reader;
    int order[64]{},endpos[64]{},used=0,steps[64]{};
    bool examine(const Byte *text) {
        used=0;
        int begin=0;
        int seen[30];fill_n(seen,a,-1);
        for(int i=0;i<N;++i) if(text[i]==a-1){
            Row sum{};
            for(int j=i;j>=begin;--j){
                int x=text[j],z=used++;
                order[z]=j;endpos[z]=i;
                if(j!=i) sum[x]=(sum[x]+1)%m.p;
                count[z]=sum;
                if(seen[x]<0) seen[x]=z;
                first[z]=seen[x];
                for(int c=0;c<a-1;c++)
                    diff[z][c]=(sum[c]+m.p-count[first[z]][c])%m.p;
            }
            begin=i+1;
        }
        return !used || walk(0,0,0,m.from[wire[order[0]]]);
    }
    bool advance(int i,int h) {
        return i==used || walk(i,h,0,m.from[wire[order[i]]]);
    }
    bool walk(int i,int h,int j,int y) {
        if(((++stats[0])&65535)==0 && double(clock())/CLOCKS_PER_SEC>end) throw Timeout{};
        for(;j<h;++j){
            int l=m.length[y];
            if(period[j]%l){
                int old=period[j],start=base[j];
                period[j]=lcm(l,old);
                bool hit=false;
                for(int k=start;k<period[j];k+=old){
                    base[j]=k;
                    if(walk(i,h,j+1,m.tick[y][k%l])){hit=true;break;}
                }
                period[j]=old;base[j]=start;
                return hit;
            }
            y=m.tick[y][base[j]%l];
        }
        int k=first[i],r=slot[k];
        slot[i]=y;
        if(k!=i && m.head[r]!=m.head[y]){stats[1]++;return false;}
        if(endpos[i]==order[i]){
            int l=m.length[y];
            int gap=h==0?1:l;
            int need=h==0?0:(base[0]+m.pos[slot[0]]-m.pos[y]+l)%l;
            period[h]=lcm(l,m.p);
            for(int v=need;v<period[h];v+=gap){
                base[h]=v;
                int next=i+1<used && endpos[i+1]==order[i+1];
                if(advance(i+1,h+next)) return true;
            }
            return false;
        }
        int pivot=-1;
        steps[i]=base[h]%m.p;
        if(k!=i && m.length[y]==m.big) {
            int v=m.pos[y]+steps[i]-m.pos[r]-steps[k]+2*m.big;
            pivot=system.push(diff[i],v);
            if(pivot==-2){stats[2]++;return false;}
        }
        int next=i+1<used && endpos[i+1]==order[i+1];
        bool ok=advance(i+1,h+next);
        system.pop(pivot);
        return ok;
    }
};
}
extern "C" int word_b(const unsigned char *b,const unsigned char *s,const unsigned char *q,
                       int n,int a,const unsigned char *text,const int *starts,int size,
                       const unsigned char *w,int N,unsigned char *out,uint64_t *stats,double left,int){
    replay::Map m(b,s,q,n);
    replay::Backwards r(m,w,a,N,stats,left);
    try {
        for(int j=0;j<size;++j) out[j]=r.examine(text+starts[j]);
    } catch (replay::Timeout &) {return -1;}
    return m.p;
}
