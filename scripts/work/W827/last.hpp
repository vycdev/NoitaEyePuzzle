// Follow-up 5. All remaining partner choices for one reader as bit planes.
// For each card, js[x] is the set of partners putting the card at x.
vector<List> symbolic;
void advance(List&out,const List&from,const List&read,int row,U alive){
    out.rows=0;
    EACH(x,from.rows){
        U set=from.js[x]&alive;
        if(!set)continue;
        int z=p.inv[x];
        EACH(r,read.rows){
            U mask=read.js[r]&set;
            if(!mask)continue;
            if(int(r)!=row){
                out.add(p.move(r,y[r],x),mask);
            }else if(z==p.q[row]){
                // Every partner has its own new destination.
                EACH(j,mask)out.add(j,bit(j));
            }else{
                out.add(p.q[row],mask&bit(z));
                out.add(z,mask&~bit(z));
            }
        }
    }
}
U simultaneous(int row,U partners,U marked){
    if(symbolic.empty())symbolic.resize(p.events.size());
    U seen[N]{},land[N]{};
    EACH(r,marked){
        seen[r]=partners;land[p.move(r,y[r],r)]=partners;
    }
    // A selected row must occur in the reduced solution, so it too
    // must be safe. Replayed independently for each partner below.
    seen[row]=partners;
    EACH(j,partners)land[p.move(row,j,row)]|=bit(j);
    U alive=partners;
    List scratch[2];
    for(int e=0;e<int(p.events.size()) && alive;e++){
        auto [h,t,g]=p.events[e];
        stats[PLANES]++;
        scratch[0].rows=0;
        scratch[0].add(p.start[g],alive);
        for(int i=0;i<t;i++)
            advance(scratch[(i+1)&1],scratch[i&1],symbolic[p.id[h][i]],row,alive);
        List&at=symbolic[e];
        at.rows=0;
        at.include(scratch[t&1]);
        U keys=0;
        EACH(r,at.rows){
            assert(!(keys&at.js[r]));
            keys|=at.js[r];
            if(!(marked&bit(r)) && int(r)!=row){
                int z=p.inv[r];
                seen[r]|=at.js[r];land[z]|=at.js[r];
                alive&=~(land[r]&seen[r]);
                alive&=~(land[z]&seen[z]);
            }
        }
        assert(!(alive&~keys));
    }
    return alive;
}
bool onePhysical(int row,int j,U marked)const{
    U bank=0,unsafe=0;
    EACH(r,marked|bit(row)){
        bank|=bit(r);
        unsafe|=bit(p.lands[r][int(r)==row?j:y[r]]);
    }
    assert(!(bank&unsafe));
    for(int h=0;h<p.H;h++){
        Deck d,prev;
        copy_n(p.b,p.n,d.begin());
        for(int t=0;t<p.w[h*T];t++){
            int g=p.w[h*T+t+1],r=find(d.begin(),d.begin()+p.n,g)-d.begin();
            prev=d;
            for(int i=0;i<p.n;i++)d[i]=prev[p.s[i]];
            swap(d[p.q[r]],d[r==row?j:y[r]]);
            bank|=bit(r);
            unsafe|=bit(find(d.begin(),d.begin()+p.n,g)-d.begin());
            if(bank&unsafe)return false;
        }
    }
    return true;
}
bool last(int a,U marked){
    assert(limit==p.n);
    const List&shortest=lists[a];
    EACH(r,shortest.rows){
        U options=shortest.js[r];
        for(int i=0;i<work.len && options;i++)
            options&=(lists[i].rows&bit(r))?lists[i].js[r]:0;
        // Check the whole intersection by enumerating the original list.
        U audit=0;
        EACH(j,shortest.js[r]){
            int i=0;
            while(i<work.len && lists[i].has(r,j))i++;
            if(i==work.len)audit|=bit(j);
        }
        assert(audit==options);
        if(!options)continue;
        if(stats[CHILD]>=cap)throw Cap{};
        ++stats[CHILD];++stats[LASTROW];stats[BITS]+=count(options);
        U result=simultaneous(r,options,marked);
        U replay=0;
        EACH(j,options)if(onePhysical(r,j,marked))replay|=bit(j);
        assert(replay==result);
        if(result){stats[FINALDEPTH]=k;return true;}
    }
    return false;
}
