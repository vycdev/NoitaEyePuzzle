// Route C. A schedule is a binary sequence of cuts. At each event store
// distance to the previous equal label in its panel. A copy forces equal
// distances after treating both pre-stretch occurrences as absent.
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <array>
#include <vector>
#include <ctime>
using namespace std;
namespace evt {
using U=uint8_t;
using Wide=unsigned __int128;
constexpr int T=160;
struct Rule {int p,t,q,u,j;};
struct Event {
    vector<Rule> rules[T];
    int h=0,lo,hi,first=T,last=-1,bar,alpha,n;
    U z[T][T][9]; // t, start, panel
    int lens[9];
    int distance[T][9],recent[9][83];
    int active[T],row[T],solution[T];
    bool blocks=false;
    int lower[9],upper[9];
    bool decide,solved=false;
    const U *fixed=nullptr;
    Wide memo[T][T]={};
    bool cached[T][T]={};
    clock_t deadline;
    uint64_t nodes=0,adj=0,probes=0,fails=0,hits=0,trials=0;

    static int64_t jump(int k) {
        int64_t s=234899046;
        for(int64_t f=16807;k;k>>=1,f=(f*f)%2147483647)
            if(k&1)s=s*f%2147483647;
        return s;
    }
    void prepare(int num,const U* sizes,const U* g,const U* spans,int nr,int alphabet,
                 int skip,int inv,int width,int blocked,int lower_bound,int stride){
        blocks=stride<0; if(blocks)stride=-stride;
        n=num; hi=width; lo=lower_bound; bar=blocked; alpha=alphabet;
        int offset[9]={};
        for(int p=0;p<n;p++){
            lens[p]=sizes[p];
            if(p)offset[p]=offset[p-1]+lens[p-1];
            h=max(h,lens[p]);
            lower[p]=T;upper[p]=-1;
            fill_n(recent[p],83,-T);
        }
        assert(h<=T && n<=9);
        for(int k=0;k<nr;k++,spans+=5){
            int p=spans[0],a=spans[1],q=spans[2],b=spans[3],m=spans[4];
            assert(a+m<=lens[p] && b+m<=lens[q]);
            first=min({first,a,b}); last=max({last,a+m-1,b+m-1});
            lower[p]=min(lower[p],a);lower[q]=min(lower[q],b);
            upper[p]=max(upper[p],a+m-1);upper[q]=max(upper[q],b+m-1);
            for(int j=1;j<m;j++)rules[max(a,b)+j].push_back({p,a+j,q,b+j,j});
        }
        // Literal list, with an independent absolute jump for each row.
        for(int s=0;s<h;s++){
            U q[83],back[83];
            int64_t state=jump(skip+s*stride);
            for(int i=0;i<alpha;i++)q[i]=i;
            for(int i=alpha-1;i>=alpha-stride;i--){
                state=state*16807%2147483647;
                int j=int((2*i*state+2147483647)/4294967294LL);
                swap(q[i],q[j]);
            }
            for(int i=0;i<alpha;i++)back[q[i]]=i;
            for(int t=s;t<(blocks?h:min(h,s+hi));t++)for(int p=0;p<n;p++)if(t<lens[p])
                z[t][s][p]=(inv?q:back)[g[offset[p]+t]];
        }
    }
    Wide step(int t,int s,int k=0){
        if(t==h){
            if(!solved){copy_n(active,h,solution);solved=true;}
            return 1;
        }
        if((++nodes & 65535)==0 && clock()>deadline)throw 1;
        active[t]=s; row[t]=blocks?k:s;
        const int index=blocks?k:0;
        ++trials;
        if(bar!=alpha){
            for(int p=0;p<n;p++)if(t<lens[p]){
                int prev=t?z[t-1][row[t-1]][p]:bar;
                if(z[t][row[t]][p]==prev){++adj;return 0;}
            }
        }
        // Cache only *after* verifying any dependence on the previous card.
        bool save=t==s && (t<=first || t>last);
        if(save && cached[t][index]){++hits;return memo[t][index];}
        for(int p=0;p<n;p++)if(t>=lower[p] && t<=upper[p])
            distance[t][p]=t-recent[p][z[t][row[t]][p]];
        for(auto x:rules[t]){
            ++probes;
            int a=distance[x.t][x.p],b=distance[x.u][x.q];
            if(a!=b && min(a,b)<=x.j){++fails;return 0;}
        }
        for(int p=0;p<n;p++)if(t>=lower[p] && t<=upper[p])
            recent[p][z[t][row[t]][p]]=t;
        Wide count=0;
        if(t+1==h) count=step(h,h);
        else if(fixed) count=step(t+1,fixed[t+1],k+(fixed[t+1]!=s));
        else {
            if(t+1-s<hi) count=step(t+1,s,k);
            if(t+1-s>=lo && !(count && decide)) count+=step(t+1,t+1,k+1);
        }
        for(int p=0;p<n;p++)if(t>=lower[p] && t<=upper[p])
            recent[p][z[t][row[t]][p]]=t-distance[t][p];
        if(save){cached[t][index]=true;memo[t][index]=count;}
        return count;
    }
};
}
extern "C" int search(int n,const uint8_t* lens,const uint8_t* prints,const uint8_t* spans,int nr,
                      int alpha,int stop,int typ,int width,int bar,int lo,int stride,
                      int once,double budget,uint8_t* witness,uint64_t* out){
    using namespace evt;
    Event e;
    e.deadline=clock()+budget*CLOCKS_PER_SEC;
    e.decide=once;
    if(once==2)e.fixed=witness;
    e.prepare(n,lens,prints,spans,nr,alpha,stop,typ,width,bar,lo,stride);
    Wide value=0;
    int status=0;
    try{value=e.step(0,0);status=value>0;}catch(int){status=-1;}
    if(status==1)copy_n(e.solution,e.h,witness);
    uint64_t r[]={uint64_t(value),uint64_t(value>>64),e.nodes,e.trials,e.adj,e.fails,e.hits,e.probes};
    copy_n(r,8,out);
    return status;
}
