// Independent replay of the positive covers. Compute the two earliest
// uses of each slot (reader and landing) in each panel. Turn these into
// pairwise forbidden prefix lengths before looking at any collection.
void dual(const Frontier&v,int frame,const B*full,int rawlen,int limit,
          int count,const B*plans,const B*fits){
    int n=v.n;
    int seen[9][83],land[9][83],forbid[9][9][84];
    U path[9][84]{};
    for(int h=0;h<v.H;h++){
        fill_n(seen[h],83,rawlen+1);
        fill_n(land[h],83,rawlen+1);
        int reads[84];
        for(int t=frame;t<=rawlen;t++){
            int g=full[h*rawlen+t-1],x=v.pos[g];
            for(int i=frame;i<=t;i++){
                if(i==t){
                    reads[t]=x;
                    seen[h][x]=min(seen[h][x],t);
                    path[h][t]=path[h][t-1]|bit(x);
                }
                int r=reads[i],j=v.q[r];
                if(!(v.D[r]&bit(j)))j=low(v.D[r]);
                x=v.mov.dst[r][x][j];
            }
            land[h][x]=min(land[h][x],t);
        }
    }
    for(int h=0;h<v.H;h++)for(int l=0;l<v.H;l++){
        auto nmax=forbid[h][l];
        fill_n(nmax,rawlen+1,rawlen+1);
        for(int r=0;r<n;r++){
            int a=seen[h][r],b=land[l][r];
            if(a<=rawlen)nmax[a]=min(nmax[a],b);
        }
        for(int a=1;a<=rawlen;a++)nmax[a]=min(nmax[a],nmax[a-1]);
    }
    for(int i=count;i-->0;){
        const B*lengths=plans+i*v.H;
        U bank=0;
        bool legal=true;
        for(int h=0;h<v.H && legal;h++){
            if(!lengths[h])continue;
            bank|=path[h][lengths[h]];
            for(int l=0;l<v.H;l++)if(lengths[l]>=forbid[h][l][lengths[h]]){
                legal=false;
                break;
            }
        }
        assert((legal && size(bank)<=limit)==bool(fits[i>>3]&(1<<(i&7))));
    }
}
