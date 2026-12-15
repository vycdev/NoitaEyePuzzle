// Second full cover decision, included inside Problem. Enumerate legal groups
// containing at least one visited site. Unvisited-only groups are free at the end.
vector<Wide> options[N];
Wide seen, neighbor[N];
int generated;
bool stop(){
    ++covers;
    return cap || ((covers&2047)==0 && late());
}
void enumerate_groups(Wide chosen,Wide more,int m,int need){
    if(stop())return;
#ifdef SPARSE
    if(countbits(chosen&~seen)>1)return;
#endif
    if(countbits(more)<need)return;
    for(Wide u=chosen;u;u&=u-1){
        int b=first(u);
        for(auto [arc,i]:arcs[b]){
            int k=visits[i].q[m]-countbits(chosen&arc);
            if(k<0 || k>need || k>countbits(more&arc) || need-k>countbits(more&~arc))return;
        }
    }
    if(!need){
        if(++generated>300000){cap=true;return;}
        for(Wide u=chosen&seen;u;u&=u-1)options[first(u)].push_back(chosen);
        return;
    }
    while(more && !cap){
        int j=first(more);
        more^=at(j);
        enumerate_groups(chosen|at(j),more&neighbor[j],m,need-1);
    }
}
bool choose(Wide left,int k){
    if(stop())return false;
    int cells=countbits(left);
    if(k>A || cells<A-k || (!cells)!=(k==A))return false;
    if(!(left&seen)){
        int j=0;
        for(Wide u=left;u;u&=u-1)book[first(u)]=k+(j++)%(A-k);
        return true;
    }
    int pivot=-1,small=1000000000;
    Wide bound=0;
    for(Wide u=left&seen;u;u&=u-1){
        int b=first(u),c=0,m=0;
        for(Wide g:options[b])if(!(g&~left)){
            c++;m=max(m,countbits(g));
        }
        if(!c)return false;
        bound+=price[m];
        if(c<small){small=c;pivot=b;}
    }
    if(bound+price[M]*countbits(left&~seen)>unit*(A-k))return false;
    for(Wide g:options[pivot])if(!(g&~left)){
        if(choose(left^g,k+1)){
            for(Wide u=g;u;u&=u-1)book[first(u)]=k;
            return true;
        }
        if(cap)break;
    }
    return false;
}
bool catalog(){
    seen=0;generated=0;
    for(int b=0;b<n;b++){
        options[b].clear();
        if(arcs[b].empty())continue;
        seen|=at(b);
        sort(arcs[b].begin(),arcs[b].end(),[](auto p,auto q){
            return countbits(p.first)<countbits(q.first);
        });
    }
    Wide all=at(n)-1;
    for(int m=M;m>1 && !cap;m--){
#ifdef SPARSE
        if(m>10)continue;
#endif
        Wide pool=0;
        for(int b=0;b<n;b++)if(stack[L][b]&bit(m))pool|=at(b);
        if(countbits(pool)<m)continue;
        for(Wide u=pool;u;u&=u-1){
            int b=first(u);
            Wide prev=0,can=0;
            int last=0;
            for(auto [arc,i]:arcs[b]){
                if(visits[i].q[m]!=last)can|=arc^prev;
                prev=arc;last=visits[i].q[m];
            }
            if(last<m-1)can|=all^at(b)^prev;
            neighbor[b]=can&pool;
        }
        for(Wide u=pool;u;u&=u-1){
            int b=first(u);
            for(Wide v=neighbor[b];v;v&=v-1){
                int j=first(v);
                if(!(neighbor[j]&at(b)))neighbor[b]^=at(j);
            }
        }
        // Anchor at the smallest visited site in the group. Unseen sites,
        // even those with smaller positions, must remain possible.
        for(Wide u=pool&seen;u && !cap;u&=u-1){
            int b=first(u);
            enumerate_groups(at(b),neighbor[b]&(u|~seen),m,m-1);
        }
    }
    for(Wide u=seen;u;u&=u-1)options[first(u)].push_back(u&-u);
#ifdef SPARSE
    for(int b=0;b<n;b++) stable_sort(options[b].begin(),options[b].end(),
        [&](Wide u,Wide v){return countbits(u&seen)>countbits(v&seen);});
#endif
    return !cap && choose(all,0);
}
