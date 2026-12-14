// 40 multipliers packed in one word. Half-sign representatives suffice since
// any interval reflected about zero is a translate of the original interval.
wide counts[4][160];
#if REVERSE
// Given an anchor, a lift relative to it in [1-L,L-1] is unique as 2L<=m.
// Thus every triple containing that anchor fits iff all the lifts fit together.
wide triple[82][82];
void prep(){
    for(int k=0;k<40;++k){
        int m=k<20?82:41, length=k<20?30:15, unit=k<20?2*k+1:k-19;
        for(int i=0;i<82;i++)for(int j=0;j<82;j++)
            for(int anchor=0;anchor<length;anchor++)
                if((i*unit+anchor)%m<length && (j*unit+anchor)%m<length){
                    triple[i][j]|=wide(1)<<k;
                    break;
                }
    }
}
template<int N> inline wide survives(const byte_t *v,const int *y){
    int d[N];
    for(int i=1;i<N;i++){
        int dx=int(v[y[i]])-int(v[y[0]]);
        d[i]=dx<0?dx+82:dx;
    }
    if constexpr(N==2)return triple[d[1]][0];
    wide good=~wide(0);
    for(int i=1;i<N;i++)for(int j=1;j<i;j++)good&=triple[d[i]][d[j]];
    return good;
}
#else
// A shortest containing arc starts at one of the observed residues.
wide left_ok[163];
void prep(){
    for(int i=-81;i<=81;i++){
        for(int u=1;u<=39;u+=2)
            if((i+82)*u%82<30)left_ok[i+81]|=wide(1)<<(u/2);
        for(int u=1;u<=20;u++)
            if((i+82)*u%41<15)left_ok[i+81]|=wide(1)<<(u+19);
    }
}
template<int N> inline wide survives(const byte_t *v,const int *y){
    int z[N];
    for(int i=0;i<N;i++)z[i]=v[y[i]];
    wide ok=0;
    for(int i=0;i<N;i++){
        wide yes=~wide(0);
        const auto *p=left_ok+81-z[i];
        for(int j=0;j<N;j++)if(i!=j)yes&=p[z[j]];
        ok|=yes;
    }
    return ok;
}
#endif
template<int N> inline wide test(u head,int index,int b,int o){
    const Group &g=groups[index];
    return survives<N>(ringbuf[(head+g.offset)&127].row[o], g.y[b]);
}
inline void mark(int stage,int offset,wide ok){
    while(ok){
        counts[stage][offset+__builtin_ctzll(ok)]++;
        ok&=ok-1;
    }
}
inline void joint(u head,u initial,u step){
    for(int b=0;b<2;b++)for(int o=0;o<2;o++){
        int base=(2*b+o)*40;
        wide ok=test<5>(head,0,b,o);
        mark(0,base,ok);
        ok&=test<5>(head,1,b,o);
        if(!ok)continue;
        mark(1,base,ok);
        for(int i=2;i<6&&ok;i++)ok&=test<3>(head,i,b,o);
        if(!ok)continue;
        mark(2,base,ok);
        for(int i=6;i<NG&&ok;i++)ok&=test<2>(head,i,b,o);
        if(!ok)continue;
        mark(3,base,ok);
        while(ok){
            printf("check %u %d\n",mul(initial,power(rowstep,step)),base+__builtin_ctzll(ok));
            ok&=ok-1;
        }
    }
}
