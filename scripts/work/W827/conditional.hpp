// Follow-up 4, used inside Engine. Compute which first choices can
// satisfy the current necessary lists together, prior to recomputing reads.
int owner=-1,partner=-1;
List prior;
U keep(int r,U mask)const{
    if(owner<0)return mask;
    if(r==p.move(owner,partner,owner))return 0;
    if(prior.rows&bit(r))mask&=~prior.js[r];
    // Eliminate exchanges that would send r's print to owner.
    int z=p.inv[r],a=p.q[r];
    if(z==a)return mask&~bit(owner);
    if(z==owner)return mask&bit(z);
    if(a==owner)return mask&~bit(z);
    return mask;
}
U recheck(int r,U mask)const{
    if(owner<0)return mask;
    if(p.lands[owner][partner]==r)return 0;
    if(prior.rows&bit(r))mask&=~prior.js[r];
    return mask&~p.bad[r][owner];
}
void prune(int room,const vector<pair<int,int>>&branches,List&deleted){
    prior.rows=0;
    for(auto [r,j]:branches){
        ++stats[CONDITIONAL];
        pickR[0]=owner=r;
        pickJ[0]=partner=j;
        if(!hit(0,1,room-1,bit(r))){
            U todo=0;
            for(int i=0;i<work.len;i++)if(!lists[i].has(r,j))todo|=bit(i);
            assert(!cover(todo,p.all^bit(r),room-1));
            deleted.add(r,bit(j));
            ++stats[SKIPPED];
        }
        prior.add(r,bit(j));
    }
    owner=partner=-1;
}
