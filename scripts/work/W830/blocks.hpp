using Wide=unsigned __int128;
struct BlockWalk {
    Work &z;
    Deck pos{},tab[256]{};
    int last[83]{},step[83]{},sep=-1;
    vector<int> jumps;
    BlockWalk(Work &z,const U *b,const U *s,const U *q,int d,int e):z(z) {
        for(int i=0;i<z.n;i++) pos[b[i]]=i;
        Deck m[4]{};
        for(int i=0;i<z.n;++i){
            m[0][i]=i;
            m[3][q[i]]=i;
            for(int k=1;k<=2;k++){
                int x=i,v=k==1?d:e;
                for(int h=0;h<abs(v);h++) x=v<0?find(s,s+z.n,x)-s:s[x];
                m[k][x]=i;
            }
        }
        set<Deck> unique;
        for(int t=0;t<256;t++){
            for(int j=0;j<z.n;++j) {
                int x=j;
                for(int k=0;k<8;k+=2) x=m[(t>>k)&3][x];
                tab[t][j]=x;
            }
            if((t&3)&&(t&12)&&(t&48)&&(t&192) && unique.insert(tab[t]).second) jumps.push_back(t);
        }
    }
    template<class T>
    bool walk(int j,int v,T code,bool jumped){
        z.tick(j);
        if(j==z.tr.N) return true;
        if(!jumped && j==z.tr.cut){
            for(int c:jumps)
                if(walk(j,v,code|(T(c)<<(j*2)),true)) return true;
            return false;
        }
        int time=j+4*jumped;
        int r=pos[z.wire[time]];
        T seq=code;
        for(int h=0;h<time;h+=4,seq>>=8) r=tab[U(seq)][r];
        int old=last[r];
        if(r!=sep){
            int u=z.tr.edge(v,old?j+1-old:0);
            if(u){
                last[r]=j+1;
                if(old) {
                    if(walk(j+1,u,code|(T(step[r])<<(2*time)),jumped)) return true;
                } else for(int k:{1,2}) {
                    step[r]=k;
                    if(walk(j+1,u,code|(T(k)<<(2*time)),jumped)) return true;
                }
                last[r]=old;
            }
        }
        if(r==sep || (sep<0 && !old)){
            if(int u=z.tr.edge(v,65)){
                int saved=sep;sep=r;
                if(walk(j+1,u,code|(T(3)<<(2*time)),jumped)) return true;
                sep=saved;
            }
        }
        return false;
    }
};
