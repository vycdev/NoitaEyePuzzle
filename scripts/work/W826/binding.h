// Extra necessary checks for four-bit lookup. Only branches on histories.
// Reset has a separate row domain d[k]. col[i][x] is the column that leads
// into i when the parent uses offset x (an actual row at reset).
using Marks=uint64_t;
constexpr Mask evenMask=0x5555,oddMask=0xaaaa;
inline bool clash(Marks a){ return (a&(a>>32))!=0; }
inline Mask allowed(Marks need,B x){
    B b=1u<<x;
    return need&b ? evenMask : need&(Marks(b)<<32) ? oddMask : 0xffff;
}

// A. Enumerate each domain once for the group of all its forced uses.
// A bit required for every remaining offset is globally necessary.
static int groups(const Problem& p, Mask *live,B *domain, Marks &fixed){
#ifdef PAIRS
    Marks required[H+1][31];
    B active=0;
#endif
    int head[H+1],tail[N];
    fill_n(head,p.k+1,-1);
    for(int i=0;i<p.n;i++){
        int parent=p.parent[i];
        Mask m=parent<0 ? 1 : live[parent];
        if(m&(m-1)) continue;
        int h=parent<0 ? p.k : __builtin_ctz(m);
        tail[i]=head[h];
        head[h]=i;
    }
    bool changed=false;
    for(int h=0;h<=p.k;h++) if(head[h]>=0){
        Marks common=~Marks(0);
        B candidates=domain[h];
        Mask restrictTo[N];
        for(int i=head[h];i>=0;i=tail[i]) restrictTo[i]=0;
        for(B vals=candidates;vals;vals&=vals-1){
            int d=__builtin_ctz(vals);
            Marks need=fixed;
            for(int i=head[h];i>=0;i=tail[i]){
                if(!(live[i]&oddMask)) need|=Marks(1)<<p.col[i][d];
                if(!(live[i]&evenMask)) need|=Marks(1)<<(32+p.col[i][d]);
            }
            if(clash(need)){
                domain[h]&=~(1u<<d);
                changed=true;
                continue;
            }
#ifdef PAIRS
            required[h][d]=need;
            if(need!=fixed) active|=1u<<h;
#endif
            common&=need;
            for(int i=head[h];i>=0;i=tail[i])
                restrictTo[i]|=allowed(need,p.col[i][d]);
        }
        if(!domain[h]) return -1;
        if(fixed!=common){ fixed=common; changed=true; }
        for(int i=head[h];i>=0;i=tail[i]){
            Mask z=live[i]&restrictTo[i];
            if(!z) return -1;
            if(z!=live[i]){ live[i]=z; changed=true; }
        }
    }
#ifdef PAIRS
    // A. For each value, seek a compatible value in every other group.
    // Wait for unary consistency so all joint requirements are current.
    if(!changed){
        for(B hs=active;hs;hs&=hs-1){
            int h=__builtin_ctz(hs);
            for(B ds=domain[h];ds;ds&=ds-1){
                int d=__builtin_ctz(ds);
                if(required[h][d]==fixed) continue;
                for(B ks=active^(1u<<h);ks;ks&=ks-1){
                    int k=__builtin_ctz(ks);
                    B ys=domain[k];
                    while(ys && clash(required[h][d]|required[k][__builtin_ctz(ys)])) ys&=ys-1;
                    if(!ys){
                        domain[h]&=~(1u<<d);
                        if(!domain[h]) return -1;
                        changed=true;
                        break;
                    }
                }
            }
        }
    }
#endif
    return changed;
}

// B. Accumulate pairs of masks for each entry, one forced edge at a time.
// For each known incoming column also intersect the possible parity choices.
static int edges(const Problem& p,B *live,B *d,B &zeros,B &ones){
    int source[N];
    B zero[H+1][31]{},one[H+1][31]{};
    bool change=false;
    for(int i=0;i<p.n;i++){
        int par=p.parent[i],h=p.k;
        if(par>=0){
            B v=live[par];
            if(v&(v-1)){ source[i]=-1; continue; }
            h=__builtin_ctz(v);
        }
        source[i]=h;
        if(live[i]&0x5555 && live[i]&0xaaaa) continue;
        for(B z=d[h];z;z&=z-1){
            int offset=__builtin_ctz(z);
            B bit=1u<<p.col[i][offset];
            if(live[i]&0x5555) zero[h][offset]|=bit;
            else one[h][offset]|=bit;
        }
    }
    for(int h=p.k;h>=0;--h){
        B allzero=~0u,allone=~0u;
        for(B x=d[h];x;x&=x-1){
            int off=__builtin_ctz(x);
            B z=zero[h][off]|zeros,o=one[h][off]|ones;
            if(z&o){
                d[h]^=1u<<off;
                change=true;
            }else{
                allzero&=z;
                allone&=o;
            }
        }
        if(!d[h]) return -1;
        if(zeros!=allzero || ones!=allone) change=true;
        zeros=allzero;
        ones=allone;
    }
    for(int i=0;i<p.n;i++){
        int h=source[i];
        if(h<0) continue;
        B keep=0;
        for(B x=d[h];x;x&=x-1){
            int off=__builtin_ctz(x);
            B v=1u<<p.col[i][off];
            if(!((zero[h][off]|zeros)&v)) keep|=0xaaaa;
            if(!((one[h][off]|ones)&v)) keep|=0x5555;
            if(keep==0xffff) break;
        }
        if(!(keep&live[i])) return -1;
        if(live[i]&~keep){ live[i]&=keep; change=true; }
    }
#ifdef PAIRS
    // B. Construct both projections of every pair relation at once.
    if(!change){
        for(int h=0;h<=p.k;h++) if(d[h]&(d[h]-1)){
            for(int j=0;j<h;j++) if(d[j]&(d[j]-1)){
                B left=0,right=0;
                for(B x=d[h];x;x&=x-1){
                    int i=__builtin_ctz(x);
                    for(B y=d[j];y;y&=y-1){
                        int k=__builtin_ctz(y);
                        if((zero[h][i]&one[j][k]) || (one[h][i]&zero[j][k])) continue;
                        left|=1u<<i;
                        right|=1u<<k;
                        if(right==d[j]) break;
                    }
                }
                if(!left || !right) return -1;
                if(left!=d[h] || right!=d[j]){
                    d[h]=left; d[j]=right;
                    change=true;
                }
            }
        }
    }
#endif
    return change;
}
