// Smaller local relations after excluding the two five-way forks.
wide counts[4][16];
byte_t legal[82][82];
void prep(){
    for(int k=0;k<4;k++){
#if REVERSE
        // Scale consecutive/spread to an interval, using either quotient ring.
        int m=k==3 ? 41 : 82, l=k==3 ? 15 : A[k];
        int u=k%2 ? l : 1;
        for(int i=0;i<82;i++)for(int j=0;j<82;j++){
            int b=u*i%m,c=u*j%m;
            if(b>c)swap(b,c);
            if(max({b,c-b,m-c})>=m+1-l)legal[i][j]|=1<<k;
        }
#else
        // Enumerate all ordered letter triples with replacement. This covers
        // every translation since the common shift cancels.
        int c[30];
        for(int i=0;i<A[k];i++)c[i]=k%2?82*i/A[k]:i;
        for(int a=0;a<A[k];a++)for(int b=0;b<A[k];b++)for(int d=0;d<A[k];d++)
            legal[(82+c[b]-c[a])%82][(82+c[d]-c[a])%82]|=1<<k;
#endif
    }
}
inline void tally(int stage,unsigned alive){
    for(;alive;alive&=alive-1)counts[stage][__builtin_ctz(alive)]++;
}
inline int delta(int b,int a){
    return b>=a?b-a:82+b-a;
}
template<bool triple> inline unsigned passes(u head,int index){
    const Group &g=groups[index];
    const Maps &r=ringbuf[(head+g.offset)&127];
    unsigned mask=0;
    for(int b=0;b<2;b++)for(int o=0;o<2;o++){
        const auto *v=r.row[o];
        const auto *y=g.y[b];
        int a=v[y[0]];
        int dx=delta(v[y[1]],a),dy=triple?delta(v[y[2]],a):0;
        mask|=unsigned(legal[dx][dy])<<(8*b+4*o);
    }
    return mask;
}
inline void suffix(u head,u initial,u step){
    unsigned live=passes<true>(head,0);
    tally(0,live);
    live&=passes<true>(head,1);
    if(!live)return;
    tally(1,live);
    for(int k=2;k<24&&live;k++)live&=passes<false>(head,k);
    if(!live)return;
    tally(2,live);
    for(int k=24;k<NG&&live;k++)live&=passes<false>(head,k);
    if(live){
        tally(3,live);
        printf("check %u %u\n",mul(initial,power(rowstep,step)),live);
    }
}
