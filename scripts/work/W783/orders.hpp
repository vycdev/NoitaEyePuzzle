// Extra schedules 4,5 are in-place cumulative with ordinary stride.
// 6..11 spend a final singleton and cover fresh, left and right composition.
static void additional(int k,int w,int typ,int n,Table &f) {
    const int stride = w-1+(typ>=6);
    assert(k>=0 && typ>=4 && typ<=11 && k+(n-1)*stride<A);
    const int op = typ<6 ? 2 : (typ-6)/2;
    Row m=eye, inverse=eye;
    for(int t=0;t<n;t++,k+=stride) {
        auto &c=cache[w-82][k];
        Row next=eye, rev=eye;
        for(int i=0;i<w;i++){
            next[i] = op==0 ? c.q[i] : op==1 ? c.q[m[i]] : m[c.q[i]];
            rev[i] = op==0 ? c.qi[i] : op==1 ? inverse[c.qi[i]] : c.qi[inverse[i]];
        }
        m=next;
        inverse=rev;
        f[t].forward=(typ&1) ? inverse : m;
        f[t].invert=(typ&1) ? m : inverse;
    }
}
