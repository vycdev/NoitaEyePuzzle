// Largest intact prefix+suffix with one possibly unequal-length gap.
// Both scans require one column injection across both retained pieces.
#include "columns.cpp"
#include <vector>
#include <ctime>
struct Best {
    int b;
    int64_t count=0,same=0;
    void see(int cost,int delta){
        if(cost<b){count=same=0;b=cost;}
        if(cost==b){count++;same+=delta==0;}
    }
};
static bool valid(Match &m){
    U names=0;
    for(int j=0;j<A;j++)if(m.dom[j]!=FULL)names|=1u<<j;
    if(m.test(names)){
        U letters=0;
        for(int v=0;v<A;v++)if(m.holder[v]>=0){
            letters|=1u<<m.holder[v];
            assert(m.dom[m.holder[v]]>>v&1);
        }
        assert(letters==names);
        return true;
    }
    U taken=0;
    for(U q=m.reached;q;q&=q-1)taken|=m.dom[low(q)];
    assert(__builtin_popcount(taken)<__builtin_popcount(m.reached));
    return false;
}
struct Work {
    const Byte *book;
    int size,n,cap;
    U forward[64],inverse[64];
    std::vector<int> F,R;
    // Relaxed prefix/suffix lengths, ignoring distinctness. Independently
    // verify the first conflict by enumerating every surviving column.
    int span(int first,int t,int step){
        U dom[A];
        std::fill(dom,dom+A,FULL);
        int h=0;
        for(;h<n;h++){
            int i=first+step*h;
            if(i<0 || i>=size)break;
            int a=book[i];
            if(!(dom[a]&=inverse[t+step*h])){
                U bad=0;
                for(int l=h;l>=0;l--)if(book[first+step*l]==a)bad|=FULL^forward[t+step*l];
                assert(bad==FULL);break;
            }
        }
        return h;
    }

    Best maximize(const int *starts,int count){
        Best best{cap+1};
        for(int z=0;z<count;z++){
            int i=starts[z];
            for(int shift=-cap;shift<=cap;shift++){
                int j=i+n+shift;
                if(j>size || std::abs(shift)>best.b)continue;
                int minskip=std::max(0,-shift);
                int maxskip=std::min(best.b,cap)-std::max(0,shift);
                if(F[z]+R[j]<n-maxskip)continue;
                // Fix prefix length. Find the longest possible suffix
                // without overlapping it in either text.
                for(int k=std::max(0,n-maxskip-R[j]);k<=std::min(F[z],n-minskip);k++){
                    Match m;
                    std::fill(m.dom,m.dom+A,FULL);
                    for(int t=0;t<k;t++)m.dom[book[i+t]]&=inverse[t];
                    int h=0;
                    U before[64];
                    int limit=std::min(R[j],n-minskip-k);
                    for(;h<limit;h++){
                        U &d=m.dom[book[j-1-h]];
                        before[h]=d;
                        if(!(d&=inverse[n-1-h])){d=before[h];break;}
                    }
                    while(h>=0 && n-k-h<=maxskip){
                        if(valid(m)){
                            best.see(n-k-h+std::max(0,shift),shift);
                            break;
                        }
                        if(h==0)break;
                        h--;
                        m.dom[book[j-1-h]]=before[h];
                    }
                }
            }
        }
        return best;
    }
    Best by_cost(const int *starts,int count){
        Best best{cap+1};
        // Fix max(d,e) and enumerate its square boundary exactly once.
        for(int b=0;b<=cap;b++){
            for(int d=0;d<=b;d++)for(int e=0;e<=b;e++){
                if(std::max(d,e)!=b)continue;
                int keep=n-e;
                for(int z=count-1;z>=0;z--){
                    int i=starts[z],j=i+keep+d;
                    if(j>size || R[j]+F[z]<keep)continue;
                    for(int k=std::min(F[z],keep);k>=std::max(0,keep-R[j]);k--){
                        Match m;
                        std::fill(m.dom,m.dom+A,FULL);
                        int t=0;
                        for(;t<keep;t++){
                            int a=book[i+t+(t<k?0:d)];
                            if(!(m.dom[a]&=forward[t+(t<k?0:e)]))break;
                        }
                        if(t==keep && valid(m))best.see(b,d-e);
                    }
                }
            }
            if(best.count)break;
        }
        return best;
    }
};
extern "C" void gap(int n,int cap,const Byte *text,int size,const int *starts,int count,
                    const Byte *y,const int8_t *D,const Byte *Q,const Byte *C,int64_t *totals){
    assert(n<=64 && cap<n);
    Work w{};
    w.book=text;w.size=size;w.n=n;w.cap=cap;
    for(int t=0;t<n;t++){
        for(int r=0;r<A+(!t);r++){
            int v=D[82*r+y[t]];
            if(v>=0)w.inverse[t]|=1u<<v;
        }
        for(int v=0;v<A;v++)for(int r=0;r<A+(!t);r++)
            if(Q[82*r+C[v]]==y[t])w.forward[t]|=1u<<v;
        assert(w.inverse[t] && w.inverse[t]==w.forward[t]);
    }
    for(int i=0;i<count;i++)w.F.push_back(w.span(starts[i],0,1));
    for(int j=0;j<=size;j++)w.R.push_back(w.span(j-1,n-1,-1));
    auto x=w.maximize(starts,count),y2=w.by_cost(starts,count);
    assert(x.b==y2.b && x.count==y2.count && x.same==y2.same);
    totals[0]=x.b;totals[1]=x.count;totals[2]=x.same;
}
