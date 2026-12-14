#include <cstdio>
// P's only affected alignments, in z = E4 coordinates. Bits 1,2,4 are
// E4/W4, E4/E5, W4/E5. All three are projections of one template.
#include <vector>
#include <cstring>
struct Req { int l,r,bit; };
static void append(std::vector<Req>& req,const B *x,const B *y,int l,int r,int bit) {
    B px[83]={},py[83]={};
    for(int t=l;t<=r;t++){
        int i=px[x[t]],j=py[y[t]];
        if(i!=j){
            // The shorter interval implies any longer one ending here.
            int a=std::max(i,j);
            if(req.empty() || req.back().bit!=bit || req.back().l<a) req.push_back({a,t,bit});
        }
        px[x[t]]=py[y[t]]=t;
    }
}
static bool cover(const std::vector<Req>& req){
    using Mask=uint64_t;
    assert(req.size()<64);
    Mask all=(Mask(1)<<req.size())-1, units[22],twos[14];
    int n1=0,n2=0;
    for(int z=57;z<=107;z++){
        Mask a=0,b=0,c=0;
        for(size_t j=0;j<req.size();j++) {
            auto t=req[j];
            if(t.l<=z && t.r>=z) (t.bit==1?a:t.bit==2?b:c)|=Mask(1)<<j;
        }
        if(!(a|b|c)) continue;
        if(z<65) units[n1++]=b;
        else if(z<68) {units[n1++]=a|b;units[n1++]=a|c;}
        else if(z<72) {
            if((a|b|c)==all) return true;
            twos[n2++]=a|b;twos[n2++]=a|c;twos[n2++]=b|c;
        } else if(z<=99){
            if((a|b)==all || (a|c)==all || (b|c)==all) return true;
        } else units[n1++]=a;
    }
    for(int i=0;i<n1;i++){
        Mask left=all^units[i];
        if(!left) return true;
        for(int j=0;j<n2;j++) if(!(left&~twos[j])) return true;
        for(int j=i+1;j<n1;j++) {
            Mask more=left&~units[j];
            if(!more) return true;
            for(int k=j+1;k<n1;k++) if(!(more&~units[k])) return true;
        }
    }
    return req.empty();
}
// Second route. Every conflict straddles z=67,71 or the final edit e.
// A cost-one break to the left of 68 can move to 67. A cost-one break
// after e can move to e. Keep every cut from 100 through e.
// After trying these choices, at most one more costly split can fit.
static bool intersect(const std::vector<Req>& req,int e){
    for(int subset=0;subset<(1<<(e-97));subset++){
        int k=__builtin_popcount(subset),l=68,r=99,demand=0;
        if(k>3) continue;
        for(auto t:req){
            if(t.l<=67 && t.r>=67 && (((subset&1)&&(t.bit&3))||((subset&2)&&(t.bit&5)))) continue;
            if(t.bit==1 && (((subset&4)&&t.l<=100&&t.r>=100) ||
                             ((subset&8)&&t.l<=101&&t.r>=101) ||
                             ((subset&16)&&t.l<=102&&t.r>=102))) continue;
            l=std::max(t.l,l);r=std::min(t.r,r);
            demand|=t.bit;
            if(k>=2 || l>r) break;
        }
        if(!demand) return true;
        if(l<=r && k+(l<72?2:3)+(demand==7)<=3) return true;
    }
    return false;
}
static bool cost4(const B *x,const B *y,const B *z,int variant,int mask){
    std::vector<Req> req;
    append(req,x,y+3,65,107,1);
    append(req,x,z+1,57,99,2);
    append(req,y+3,z+1,65,99,4);
    int check=0;
    for(auto t:req){
        int bits=0;
        if(t.l<=67 && t.r>=67 && t.bit!=4) bits|=1;
        if(t.l<=71 && t.r>=71 && t.bit!=1) bits|=2;
        if(t.l<=101+variant && t.r>=101+variant && t.bit==1) bits|=4;
        assert(bits);
        if(!(bits&(bits-1))) check|=bits;
    }
    if(check!=mask){fprintf(stderr,"check %d mask %d ",check,mask); for(auto t:req) fprintf(stderr,"[%d,%d] %d ",t.l,t.r,t.bit); fprintf(stderr,"\n");} assert(check==mask);
    if(check!=7) return false;
    bool cheap=cover(req);
    if(cheap!=intersect(req,101+variant)){fprintf(stderr,"variant %d cheap %d ",variant,cheap); for(auto t:req) fprintf(stderr,"[%d,%d] %d ",t.l,t.r,t.bit); fprintf(stderr,"\n");} assert(cheap==intersect(req,101+variant));
    return !cheap;
}

// Fast lookup for the H,O,M thresholds. Hash a length-25 previous-distance
// pattern, then extend each candidate with exact maps, including collisions.
static bool fullscan(const B *tx,const Deck *moves) {
    constexpr int L[]={98,102,117,101,136,123,118,119,113};
    B rows[9][136];
    int head[2048],links[1027],panel[1027],start[1027],count=0;
    uint64_t sig[1027],power[26];
    std::memset(head,-1,sizeof(head));
    power[0]=1;
    for(int i=1;i<=25;i++) power[i]=power[i-1]*31337;
    struct Hit {int p,q,a,b,len;};
    std::vector<Hit> hits;
    for(int p=0;p<9;p++){
        Deck d;
        std::iota(d.begin(),d.end(),0);
        int last[83],next[136]={};
        std::fill(last,last+83,-1000);
        uint64_t hash=0;
        for(int t=0;t<L[p];t++){
            auto &u=moves[*tx];
            int x=d[*tx++];
            rows[p][t]=x;
            Deck tmp;
            for(int j=0;j<83;j++) tmp[j]=d[u[j]];
            d=tmp;
            int dist=t-last[x];
            if(dist<25) next[t-dist]=dist;
            last[x]=t;
            hash=hash*31337+(dist<25?dist:0);
            if(t>=25 && next[t-25]){
                int remove=next[t-25];
                hash-=remove*power[25-remove];
            }
            if(t<24) continue;
            int slot=(hash^(hash>>32))&2047;
            panel[count]=p;start[count]=t-24;sig[count]=hash;
            links[count]=head[slot];head[slot]=count++;
        }
    }
    for(int j=0;j<count;j++){
        for(int i=links[j];i>=0;i=links[i]){
            if(sig[i]!=sig[j] || panel[i]==panel[j] || start[i]==start[j]) continue;
            int p=panel[i],q=panel[j],a=start[i],b=start[j];
            B f[83]={},g[83]={};
            int n=0,r=0,diff=0;
            while(a+n<L[p] && b+n<L[q]){
                int x=rows[p][a+n],y=rows[q][b+n];
                if((f[x] && f[x]!=y+1)||(g[y] && g[y]!=x+1)) break;
                r+=f[x]!=0;
                f[x]=y+1;g[y]=x+1;
                diff+=x!=y;
                n++;
            }
            if(n<25 || r<3 || !diff) continue;
            if(a && b){
                int x=rows[p][a-1],y=rows[q][b-1];
                if((!f[x] || f[x]==y+1)&&(!g[y] || g[y]==x+1)) continue;
            }
            hits.push_back({p,q,a,b,n});
        }
    }
    int h=0,o=0,m=0;
    for(auto u:hits){
        int earlier=0,depth=0,over=0;
        for(auto v:hits) if(u.p==v.p && u.q==v.q && u.a-u.b==v.a-v.b){
            earlier+=v.a<u.a;
            depth+=v.a<=u.a && u.a<v.a+v.len;
            over+=v.a<u.a && u.a+12<=v.a+v.len;
        }
        h+=!earlier;
        // Count only the first overlap per diagonal.
        if(over){
            bool prior=false;
            for(auto v:hits) if(u.p==v.p && u.q==v.q && u.a-u.b==v.a-v.b && v.a<u.a)
                for(auto w:hits) if(w.p==u.p && w.q==u.q && w.a-w.b==u.a-u.b && w.a<v.a && w.a+w.len>=v.a+12) prior=true;
            o+=!prior;
        }
        m=std::max(m,depth);
    }
    return h>=12 && o>=3 && m>=4;
}
