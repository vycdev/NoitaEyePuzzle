// Fast rejection on equality only. Reset both panels after their
// common prefix, early-out on any disagreement with the requested mask.
bool early(int p,int q,int start,int stop,int mask,bool check_count) {
    octet x[2][83],y[2][83];
    for(int i=0;i<83;i++) x[0][i]=y[0][i]=i;
    bool seen[83]={};
    int count=0,t=0;
    for (int c=start;c<=stop;c++,mask>>=1,t^=1) {
        int a=tx[p][c], b=tx[q][c];
        int i=x[t][a],j=y[t][b];
        if ((i!=j)!=(mask&1)) return false;
        if (check_count && c>=25 && i!=j) {
            count+=!seen[i]+!seen[j];
            seen[i]=seen[j]=true;
        }
        if (c==stop) break;
        for(int h=0;h<83;h++) {
            x[t^1][h]=x[t][base[h]];
            y[t^1][h]=y[t][base[h]];
        }
        swap(x[t^1][u[a]],x[t^1][v[a]]);
        swap(y[t^1][u[b]],y[t^1][v[b]]);
    }
    return !check_count || count==13;
}
constexpr int MASK1=15|(15<<8);
constexpr int MASK2=15|(1<<7)|(7<<11)|(3<<15)|(1<<20);
bool matches() {
    return early(0,1,25,49,MASK1,false) && early(6,8,21,42,MASK2,true);
}
int incompatible() {
    int result=0;
    for(int i=0;i<18;i++) for(int j=0;j<i;j++) {
        const Atlas &w=windows[i],&v=windows[j];
        if(w.p!=v.p || w.q!=v.q || w.b-w.a!=v.b-v.a) continue;
        if(min(w.a+w.n,v.a+v.n)<=max(w.a,v.a)) continue;
        int f[83],g[83];
        fill(f,f+83,-1);fill(g,g+83,-1);
        for(int c=min(w.a,v.a);c<max(w.a+w.n,v.a+v.n);c++) {
            int x=ct[w.p][c],y=ct[w.q][c+w.b-w.a];
            if((f[x]!=-1 && f[x]!=y)||(g[y]!=-1 && g[y]!=x)) {
                ++result;break;
            }
            f[x]=y;g[y]=x;
        }
    }
    return result;
}
