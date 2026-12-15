#include "block.cpp"
// Keep only column domains for a fixed shift's maximal deletion.
struct Choice {
    std::array<U,A> dom;
    int start,k,shift;
};

static std::vector<Choice> pool(Work &w,const int *starts,int count){
    std::vector<Choice> answer;
    int n=w.n;
    for(int z=0;z<count;z++){
        int i=starts[z];
        for(int shift=-w.cap;shift<=w.cap;shift++){
            int keep=n-w.cap+std::max(0,shift);
            int end=i+n+shift;
            if(end>w.size || w.F[z]+w.R[end]<keep)continue;
            for(int k=std::max(0,keep-w.R[end]);k<=std::min(w.F[z],keep);k++){
                Match m;
                std::fill(m.dom,m.dom+A,FULL);
                int t=0;
                for(;t<keep;t++){
                    int clock=t<k?t:t+n-keep;
                    int pos=t<k?i+t:end-keep+t;
                    if(!(m.dom[w.book[pos]]&=w.inverse[clock]))break;
                }
                bool hit=t==keep && valid(m);
                Choice c{{},i,k,shift};
                c.dom.fill(FULL);
                int e=n-keep;
                // Reverse the retained portion directly, omitting clocks
                // k..k+e-1. Confirm identical domains on every success.
                bool ok=true;
                for(int s=n-1;s>=0;s--){
                    if(s>=k && s<k+e)continue;
                    int a=w.book[i+s+(s>=k?shift:0)];
                    if(!(c.dom[a]&=w.forward[s])){ok=false;break;}
                }
                assert((t==keep)==ok);
                if(ok)assert(std::equal(c.dom.begin(),c.dom.end(),m.dom));
                if(hit)answer.push_back(c);
            }
        }
    }
    return answer;
}

extern "C" int list_blocks(int n,int cap,const Byte *text,int size,const int *starts,int count,
                           const Byte *y,const int8_t *D,const Byte *Q,const Byte *C,
                           int limit,int *serial,U *domains){
    Work w{};
    assert(n<=64 && n>cap);
    w.n=n;w.cap=cap;w.book=text;w.size=size;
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
    auto choices=pool(w,starts,count);
    if(int(choices.size())>limit)return -1;
    int z=0;
    for(const auto &c:choices){
        serial[3*z]=c.start;serial[3*z+1]=c.k;serial[3*z+2]=c.shift;
        std::copy(c.dom.begin(),c.dom.end(),domains+A*z);
        z++;
    }
    return z;
}
extern "C" int common_sets(const U *left,const U *right,int l,int r,int cap,int *found){
    int z=0;
    for(int i=0;i<l;i++)for(int j=0;j<r;j++){
        bool ok=true;
        for(int a:{29,0,8,19,13})if(!(left[i*A+a]&right[j*A+a])){ok=false;break;}
        if(!ok)continue;
        for(int a=0;a<A;a++)if(!(left[i*A+a]&right[j*A+a])){ok=false;break;}
        if(!ok)continue;
        if(z==cap)return -1;
        found[2*z]=i;found[2*z+1]=j;
        z++;
    }
    return z;
}
