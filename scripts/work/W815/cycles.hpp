// Second completion solver. Work on 83 *physical* cards, following the
// pre->post arrows on common components. For a path starting with an
// after-only observation and ending in a before-only observation, the free
// closure of that path would identify their two template components.
// If the actual solution uses a larger cycle, group the paths first.
// With budget two we need consider only groups of size 1, 2 and 3.
struct Closure {
    int a[84], b[84], k=0;
};
bool feasible(const Charts& h);
bool glue(Charts& t,int x,int y){
    if(x==y) return true;
    for(int i=0;i<t.q;i++){
        auto& e=t.neq[i];
        if(e[0]==x) e[0]=y;
        if(e[1]==x) e[1]=y;
        if(e[0]==e[1]) return false;
    }
    for(auto& row:t.at) if(row[x]){
        if(row[y]) return false;
        row[y]=row[x]; row[x]=0;
    }
    return true;
}
bool assign_cycles(const Charts& h,const Closure& w,Mask remaining,int spare){
    if(!remaining) return feasible(h);
    int i=bit(remaining);
    remaining^=Mask(1)<<i;
    Charts t=h;
    if(glue(t,w.a[i],w.b[i]) && assign_cycles(t,w,remaining,spare)) return true;
    if(!spare) return false;
    if(assign_cycles(h,w,remaining,spare-1)) return true;
    for(Mask r=remaining;r;r&=r-1){
        int j=bit(r);
        Mask others=remaining^(Mask(1)<<j);
        t=h;
        if(!glue(t,w.a[i],w.b[j])) continue;
        Charts u=t;
        if(glue(u,w.a[j],w.b[i]) && assign_cycles(u,w,others,spare-1)) return true;
        if(spare<2) continue;
        for(Mask v=others;v;v&=v-1){
            int k=bit(v);
            u=t;
            if(glue(u,w.a[j],w.b[k]) && glue(u,w.a[k],w.b[i]) &&
               assign_cycles(u,w,others^(Mask(1)<<k),spare-2)) return true;
        }
    }
    return false;
}
bool feasible(const Charts& h){
    int worst=0, spare=0;
    Closure best{};
    for(int r=0;r<4;r++){
        int pre[84]={},post[84]={},succ[84]={},pred[84]={};
        for(int z=0;z<h.size;z++){
            int x=h.at[2*r][z], y=h.at[2*r+1][z];
            if(x && y) {succ[x]=y; pred[y]=x;}
            else if(x) pre[x]=z+1;
            else if(y) post[y]=z+1;
        }
        int rank=0;
        Closure w{};
        for(int y=1;y<=83;y++) if(!pred[y]){
            int x=y;
            while(succ[x]) {
                int next=succ[x]; succ[x]=0; x=next;
                if(++rank>2) return false;
            }
            if(post[y] && pre[x]){
                w.a[w.k]=pre[x]-1;
                w.b[w.k++]=post[y]-1;
            }
        }
        for(int v=1;v<=83;v++) if(succ[v]){
            int x=v;
            rank--;
            while(succ[x]){
                int next=succ[x]; succ[x]=0; x=next;
                if(++rank>2) return false;
            }
        }
        if(rank+w.k>2 && rank+w.k>worst){
            worst=rank+w.k; best=w; spare=2-rank;
        }
    }
    return !worst || assign_cycles(h,best,(Mask(1)<<best.k)-1,spare);
}
