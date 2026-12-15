// Route A. A path consists of half-open edges [s,e). Reverse traversal.
// Use W783's absolute-draw table, verified in both swap orders.
#include <ctime>
#define fork w783fork
#include "../W783/clock.cpp"
#undef fork

namespace rev {
using Count=unsigned __int128;
using LL=uint64_t;
struct Test { int p,a,b,q,c,d; }; // equality p[a]=p[b] iff q[c]=q[d]
struct Ban {
    int t[4],s[4];
    // Every edge containing t with this start, regardless of its end.
    bool hit(const int* begin) const {
        return s[0]>=0 && s[0]==begin[t[0]] && s[1]==begin[t[1]] &&
               s[2]==begin[t[2]] && s[3]==begin[t[3]];
    }
    void learn(Test x,const int* begin) {
        t[0]=x.a; t[1]=x.b; t[2]=x.c; t[3]=x.d;
        for(int i=0;i<4;i++) s[i]=begin[t[i]];
    }
};
struct Path {
    int h=0,limit,low=T,high=-1,bar,n,lo;
    U z[9][T][T]; // panel, clock, covering start
    int begin[T+1],answer[T];
    bool good[T][T+1]={}; // doubles through the right boundary
    vector<Test> when[T];
    Ban last[T];
    Count memo[T+1]={};
    bool done[T+1]={};
    LL nodes=0,tries=0,maps=0,bars=0,reuse=0,links=0;
    clock_t deadline;
    const U* fixed=nullptr;
    bool once,found=false;
    void load(int num,const U* lens,const U* prints,const U* spans,int nr,
              int alpha,int stop,int typ,int width,int blocked,int lower,int stride) {
        limit=width; lo=lower; n=num; bar=blocked;
        assert(n<=9 && limit<=T && alpha<=83 && lo>=1);
        for(int p=0;p<n;p++) h=max(h,int(lens[p]));
        assert(h<=T && h>0);
        Row undo[T];
        if(alpha==83 && stride==82) {
            Table f;
            generate(stop,83,typ,h,f);
            for(int t=0;t<h;t++) undo[t]=f[t].invert;
        } else {
            auto state=jump(stop);
            for(int t=0;t<h;t++) {
                Row q=eye;
                for(int i=alpha-1;i>=alpha-stride;i--) {
                    state=state*G%P;
                    swap(q[i],q[(state*i+P/2)/P]);
                }
                for(int a=0;a<alpha;a++) {
                    if(typ) undo[t][a]=q[a];
                    else undo[t][q[a]]=a;
                }
            }
        }
        for(int p=0;p<n;p++){
            for(int t=0;t<lens[p];t++)
                for(int s=max(0,t-limit+1);s<=t;s++) z[p][t][s]=undo[s][prints[t]];
            prints+=lens[p];
        }
        for(int s=0;s<h;s++) {
            bool ok=true;
            for(int e=s+1;e<=min(s+limit,h);e++){
                bool seam=true;
                for(int p=0;p<n;p++){
                    if(e>lens[p]) continue;
                    int x=z[p][e-1][s];
                    if(e==1) ok &= bar!=x;
                    if(e>s+1) ok &= x!=z[p][e-2][s];
                    if(e<lens[p]) seam &= x!=z[p][e][e];
                }
                good[s][e]=blocked==alpha || (ok && seam);
            }
        }
        for(int k=0;k<nr;k++,spans+=5){
            int p=spans[0],a=spans[1],q=spans[2],b=spans[3],m=spans[4];
            assert(a+m<=lens[p] && b+m<=lens[q]);
            low=min({low,a,b}); high=max({high,a+m-1,b+m-1});
            for(int i=0;i<m;i++) for(int j=i+1;j<m;j++)
                when[min(a,b)+i].push_back({p,a+i,a+j,q,b+i,b+j});
        }
        for(auto &b:last){b={}; b.s[0]=-1;}
        begin[h]=h;
    }
    bool check(int s,int e){
        fill(begin+s,begin+e,s);
        for(int i=max(s,low);i<e && i<=high;i++){
            // Each ban was established by a particular column comparison.
            // Retain one per activation clock. Replacement only costs time.
            if(last[i].hit(begin)){++reuse; return false;}
            for(const auto &x:when[i]) {
                ++links;
                bool l=z[x.p][x.a][begin[x.a]]==z[x.p][x.b][begin[x.b]];
                bool r=z[x.q][x.c][begin[x.c]]==z[x.q][x.d][begin[x.d]];
                if(l!=r){last[i].learn(x,begin); return false;}
            }
        }
        return true;
    }
    Count visit(int e) {
        if(!e){
            if(!found){copy_n(begin,h,answer); found=true;}
            return 1;
        }
        // Outside the copy region all suffixes with first start e
        // induce the same obligations on the remaining prefix.
        bool merge=e>high || e<=low;
        if(merge && done[e]) return memo[e];
        if((++nodes & 8191)==0 && clock()>deadline) throw 1;
        Count ans=0;
        for(int s=max(0,e-limit);s<=e-(e==h?1:lo);s++) {
            if(fixed && fixed[e-1]!=s) continue;
            ++tries;
            if(!good[s][e]){++bars;continue;}
            if(!check(s,e)){++maps;continue;}
            ans+=visit(s);
            if(once && ans) return ans;
        }
        if(merge){done[e]=true;memo[e]=ans;}
        return ans;
    }
};
}
extern "C" int search(int n,const U* lens,const U* prints,const U* spans,int nr,
                      int alpha,int stop,int typ,int limit,int bar,int lo,int stride,
                      int once,double budget,U* witness,uint64_t* out){
    using namespace rev;
    Path a;
    a.once=once;
    if(once==2) a.fixed=witness;
    a.deadline=clock()+budget*CLOCKS_PER_SEC;
    a.load(n,lens,prints,spans,nr,alpha,stop,typ,limit,bar,lo,stride);
    int status=0;
    Count v=0;
    try{v=a.visit(a.h);status=v>0;}catch(int){status=-1;}
    if(status==1) copy_n(a.answer,a.h,witness);
    LL fields[]={LL(v),LL(v>>64),a.nodes,a.tries,a.bars,a.maps,a.reuse,a.links};
    copy_n(fields,8,out);
    return status;
}
