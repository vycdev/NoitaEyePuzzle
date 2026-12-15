#include "geometry.cpp"
namespace {
struct Mapping {
    int f[83],g[83];
    Mapping() {std::fill_n(f,83,-1); std::fill_n(g,83,-1);}
    bool put(int a,int b) {
        if(f[a]!=-1 || g[b]!=-1) return f[a]==b;
        f[a]=b;g[b]=a;
        return true;
    }
    void add(const Byte*x,const Byte*y,int n) {
        for(int i=0;i<n;++i) assert(put(x[i],y[i]));
    }
};
// Alternating paths or cycles of two partial matchings on the bipartite graph.
// Start paths at an endpoint, then take the remaining cycles.
int distance(const Mapping &a,const Mapping &b,int size) {
    auto link=[&](int i,const Mapping& m){
        return i>=size?m.g[i-size]:(m.f[i]<0?-1:m.f[i]+size);
    };
    bool seen[166]={};
    int cost=0;
    for(int cycles=0;cycles<=1;cycles++) for(int i=0;i<2*size;i++) if(!seen[i]){
        int u=link(i,a),v=link(i,b);
        if(u==v) continue;
        if(!cycles && u>=0 && v>=0) continue;
        int n=0,x=i;
        bool first=u>=0;
        while(x!=-1 && !seen[x]){
            seen[x]=true;
            x=link(x,first?a:b);
            first=!first;
            n+=x!=-1;
        }
        assert((x==i)==bool(cycles));
        cost+=n/2-cycles;
    }
    return cost;
}
bool differs(const Byte*x,const Byte*y,int j) {
    for(int i=0;i<j;++i) if(x[i]==x[j] && y[i]==y[j]) return false;
    return true;
}
struct Query {
    const Byte *x,*y;
    int pad;
    int *out;
    // 0: two changes without swap bound, 1: adjacent, 2: adjacent + outer.
    int test(int i,int j,int level) {
        if(!differs(x,y,i)||!differs(x+i+1,y+i+1,j-i-1)) return -1;
        if(level==0) return 0;
        if(!Bridge().possible(x,y,j,i)||!Bridge().possible(x+i+1,y+i+1,43-i,j-i-1)) return 0;
        if(level==1) return 1;
        Mapping a,c;
        a.add(x,y,i); c.add(x+j+1,y+j+1,43-j);
        return distance(a,c,83)<=4 ? 2 : 1;
    }
    void record(int u,int v,int i,int j,int level) {
        for(int k=0;k<=level;k++){
            int *r=out+5*k;
            if(!r[0]) {r[1]=u+1;r[2]=v+1;r[3]=i;r[4]=j;}
            r[0]++;
        }
    }
};
void two(const Byte *x,const Byte*y,int n,int m,int lo,int pad,int *out,bool second) {
    if(!second) {
        for(int d=44+lo-n;d<=m-44-lo;d++) if(d) {
            int a=lo+std::max(0,-d);
            int len=std::min(n,m-d)-a;
            Ranges r(x+a,y+a+d,len);
            for(int s=0;s+44<=len;s++) {
                Query q{x+a+s,y+a+s+d,pad,out};
                int left=std::min(42-pad,r.latest[s]+1-s);
                int right=std::max(pad+1,r.earliest[s+43]-1-s);
                for(int i=pad;i<=left;i++){
                    int end=std::min(43-pad,r.latest[s+i+1]+1-s);
                    for(int j=std::max(i+1,right);j<=end;j++)
                        q.record(a+s,a+s+d,i,j,q.test(i,j,2));
                }
            }
        }
    } else {
        for(int a=lo;a+44<=n;a++) for(int b=lo;b+44<=m;b++) if(a!=b) {
            Query q{x+a,y+b,pad,out};
            int l=prefix(q.x,q.y,44,1),r=prefix(q.x+43,q.y+43,44,-1);
            for(int i=pad;i<=std::min(l,42-pad);i++) {
                int mid=prefix(q.x+i+1,q.y+i+1,43-i,1);
                for(int j=std::max(i+1,43-r);j<=std::min(43-pad,i+1+mid);j++)
                    q.record(a,b,i,j,q.test(i,j,2));
            }
        }
    }
}
// x is the longer row. A gap at i leaves x[0:i],x[i+1:width].
void extra(const Byte *x,const Byte*y,int n,int m,int lo,int pad,int width,int *out,bool second) {
    for(int a=lo;a+width<=n;a++) for(int b=lo;b+width-1<=m;b++) if(a!=b){
        int l,r;
        if(second){
            // Pairwise equality discrepancies, without label maps.
            l=r=width-1;
            for(int j=0;j<width-1;j++){
                for(int k=0;k<j;k++){
                    if((x[a+k]==x[a+j])!=(y[b+k]==y[b+j])) l=std::min(l,j);
                    if((x[a+k+1]==x[a+j+1])!=(y[b+k]==y[b+j])) r=std::min(r,width-2-k);
                }
            }
        } else {
            l=prefix(x+a,y+b,width-1,1);
            r=prefix(x+a+width-1,y+b+width-2,width-1,-1);
        }
        int start=std::max(pad,width-1-r),end=std::min(l,width-pad-1);
        if(end<start)continue;
        if(!out[0]) {out[1]=a+1;out[2]=b+1;out[3]=start;out[4]=-1;}
        out[0]+=end-start+1;
    }
}
}
extern "C" int mindistance(const Byte *f,const Byte*g,int n){
    Mapping a,b;
    for(int j=0;j<n;j++){
        if(f[j]<n) assert(a.put(j,f[j]));
        if(g[j]<n) assert(b.put(j,g[j]));
    }
    return distance(a,b,n);
}
extern "C" void changes(const Byte *x,const Byte*y,int n,int m,int first,int pad,int mode,int *out){
    two(x,y,n,m,first-1,pad,out,mode);
    for(int w=44;w<=45;w++) {
        extra(x,y,n,m,first-1,pad,w,out+15+10*(w-44),mode);
        extra(y,x,m,n,first-1,pad,w,out+20+10*(w-44),mode);
    }
}
