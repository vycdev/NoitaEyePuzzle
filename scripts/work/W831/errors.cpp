// Minimum number of missing action groups over ALL duration tables.
// In each track system the copy groups are a linearly ordered axis.
// A hole splits every overlap at that coordinate.
#include "../W800/forward.cpp"
namespace repair {
using namespace front;
using L=uint64_t;
struct LinkAt {int p,a,q,b,id;};
struct Column {int n=0;LinkAt compare[9];};
struct Score {
    L nodes=0,legal=0,leaves=0,ties=0,best=52;
    L hist[52]={},one[51]={},samples[52]={};
    void report(L *out)const{
        for(auto v:{nodes,legal,leaves,best,ties})*out++=v;
        for(auto v:hist)*out++=v;
        for(auto v:one)*out++=v;
        for(auto v:samples)*out++=v;
    }
};
static vector<L> singles;
struct Context:Score {
    Column col[51];
    const U *bin,*z;
    int h;
    U step[6]={};
    int path[N]={};
    clock_t limit;
    bool reverse;
    int bound;
    void init(int height,const U* labels,const U* b,int nr,const U* spans,int backwards,int upper,double seconds){
        h=height;bin=b;z=labels;reverse=backwards;bound=upper;
        limit=clock()+seconds*CLOCKS_PER_SEC;
        for(int i=0;i<nr;++i,spans+=6){
            int p=spans[0],a=spans[1],q=spans[2],t=spans[3],n=spans[4],axis=spans[5];
            for(int j=0;j<n;j++){
                auto &c=col[axis+j];
                c.compare[c.n++]={p,a+j,q,t+j,i};
            }
        }
    }
    void tick(){
        if(((++nodes)&65535)==0 && clock()>limit)throw 1;
    }
    virtual void evaluate(L mult){
        ++leaves;legal+=mult;
        // last in traversal order. The nearer unequal match gives the
        // narrowest offending interval ending at this column on this map.
        U here[9][2][83]={};
        int total=0,discard=0,lo=0,hi=50;
        for(int t=1;t<=51;t++){
            int u=reverse?51-t:t-1;
            const auto &c=col[u];
            bool conflict=false;
            for(int j=0;j<c.n;j++){
                const auto &[p,a,q,b,id]=c.compare[j];
                int x=z[(p*h+a)*16+a-path[a]],y=z[(q*h+b)*16+b-path[b]];
                U &l=here[id][0][x],&r=here[id][1][y];
                if(l!=r){
                    int m=max(l,r);
                    if(reverse){
                        if(m){lo=max(lo,u);hi=min(hi,51-m);}
                    }else{
                        lo=max(lo,m-1);hi=min(hi,u);
                    }
                    if(m>discard)conflict=true;
                }
                l=r=t;
            }
            if(conflict){
                discard=t;
                if(++total>bound || (bound==52 && L(total)>best))return;
            }
        }
        hist[total]+=mult;
        if(L(total)<best){best=total;ties=0;}
        if(L(total)==best)ties+=mult;
        if(total<=1){
            assert(total==0 || lo<=hi);
            L code=0;
            for(int k=5;k>=0;k--)code=16*code+max(0,step[k]-1);
            if(total==1 && reverse){
                singles.push_back(code);singles.push_back(mult);
                singles.push_back(lo);singles.push_back(hi);
            }
            if(total==1)for(int j=lo;j<=hi;++j){
                one[j]+=mult;
                if(!samples[j])samples[j]=code;
            }
            if(!total)samples[51]=code;
        }else assert(lo>hi);
        if(L(total)==best && total>1){
            L code=0;
            for(int k=5;k>=0;k--)code=16*code+max(0,step[k]-1);
            samples[51]=code;
        }
    }
};
struct Forward:Context {
    int choices[N]={};
    void run(int s,L mult){
        tick();
        if(s==h){evaluate(mult);return;}
        int k=bin[s],known=step[k];
        int mask=choices[s];
        if(known)mask&=1<<known;
        int e=s;
        while(mask){
            int len=__builtin_ctz(mask);mask&=mask-1;
            int last=min(h,s+len);
            while(e<last)path[e++]=s;
            step[k]=len;
            if(last==h){
                evaluate((known?mult:mult/15)*(1+__builtin_popcount(mask)));
                break;
            }
            run(last,known?mult:mult/15);
        }
        step[k]=known;
    }
};
struct Backward:Context {
    bool seam[N][17]={};
    // Bind only after following every deterministic step. An unknown
    // last length is allowed to be longer than the observed final piece.
    void go(int s,L mult){
        tick();
        while(s<h && step[bin[s]]){
            int len=step[bin[s]];
            if(!seam[s][len])return;
            int e=min(h,s+len);
            fill(path+s,path+e,s);
            s=e;
        }
        if(s==h){evaluate(mult);return;}
        int k=bin[s];
        for(int len=16;len>=2;--len)if(seam[s][len]){
            step[k]=len;
            int e=min(h,s+len);
            if(e==h && len>max(2,h-s))continue;
            fill(path+s,path+e,s);
            if(e==h)evaluate(mult/15*(17-len));
            else go(e,mult/15);
        }
        step[k]=0;
    }
};
}
extern "C" int sensitivity(int h,const uint8_t* data,const uint8_t* edges,const uint8_t* bins,int q,
                 int nr,const uint8_t* spans,int backward,int bound,double seconds,uint64_t* out){
    using namespace repair;
    singles.clear();
    L mult=1;for(int i=0;i<q;i++)mult*=15;
    try{
        if(!backward){
            Forward a;
            a.init(h,data,bins,nr,spans,0,bound,seconds);
            for(int s=0;s<h;s++)for(int l=2;l<=16;l++)if(edges[s*(h+1)+min(h,s+l)])a.choices[s]|=1<<l;
            a.run(0,mult);
            a.report(out);
        }else{
            Backward b;
            b.init(h,data,bins,nr,spans,1,bound,seconds);
            for(int s=0;s<h;s++)for(int l=2;l<=16;l++)b.seam[s][l]=edges[s*(h+1)+min(h,s+l)];
            b.go(0,mult);
            b.report(out);
        }
    }catch(int){return -1;}
    return 0;
}
extern "C" void physical(int n,const uint8_t* lens,const uint8_t* g,int stop,int inv,int bar,
                         uint8_t *labels,uint8_t *edges){
    using namespace front;
    Walker x;
    x.prepare(n,lens,g,nullptr,0,83,stop,inv,16,bar,2,82);
    int h=x.length;
    for(int s=0;s<h;s++){
        bool valid=true;
        for(int j=s;j<min(s+16,h);j++){
            for(int p:x.panels[j]){
                int v=x.labels[p][s][j];
                labels[(p*h+j)*16+j-s]=v;
                if(!j && v==bar)valid=false;
                if(j>s && v==x.labels[p][s][j-1])valid=false;
            }
            bool clean=valid;
            int e=j+1;
            if(e<h){
                if(e==s+1)continue;
                for(int p:x.panels[e])if(x.labels[p][e][e]==x.labels[p][s][j])clean=false;
            }
            edges[s*(h+1)+e]=clean;
        }
    }
}

extern "C" int get_singles(uint64_t* out){
    if(out)copy(repair::singles.begin(),repair::singles.end(),out);
    return int(repair::singles.size());
}
