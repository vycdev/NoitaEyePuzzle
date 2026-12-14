// Included after Trace. At q=m, derive implications for each rank y by
// intersecting unavoidable exclusions over the possible inverse images z.
using Bans=array<Mask,N>;
Bans derive(Trace &t,int m){
    Bans conflict{};
    if(!m)return conflict;
    Mask full=bit(t.n)-1;
    for(int y=0;y<t.n;y++){
        vector<int> groups[MAXQ];
        for(int i:t.times[y])groups[t.e[i].b].push_back(i);
        for(int b=0;b<t.q;b++)if(groups[b].size()>1){
            Mask exclusions[N]={};
            for(int i:groups[b]){
                Mask suffix=0;
                for(int j=i-1;j>=t.e[i].first;--j){
                    int z=t.e[j].y;
                    if(!(suffix&bit(z)))exclusions[z]|=suffix;
                    suffix|=bit(z);
                }
                for(Mask absent=full^suffix;absent;absent&=absent-1)
                    exclusions[low(absent)]|=suffix;
            }
            Mask must=full;
            for(int z=0;z<t.n;z++)
                if(!(exclusions[z]&bit(y)) && countbits(exclusions[z])<=t.n-m)must&=exclusions[z];
            conflict[y]|=must;
            for(;must;must&=must-1)conflict[low(must)]|=bit(y);
        }
    }
    return conflict;
}
Bans confirm(Trace &t,int m){
    Bans bad{};
    if(!m)return bad;
    // Forward walk. Record the set since each occurrence z, including
    // positions before the first z, grouped by (bucket, destination).
    vector<array<Mask,N>> omit(t.q*t.n);
    vector<int> multiplicity(t.q*t.n);
    Mask last[N];
    for(int i=0;i<int(t.e.size());i++){
        auto a=t.e[i];
        if(a.first==i)fill_n(last,t.n,0);
        int k=a.b*t.n+a.y;
        multiplicity[k]++;
        for(int z=0;z<t.n;z++){
            omit[k][z]|=last[z];
            if(z==a.y)last[z]=0;
            else last[z]|=bit(a.y);
        }
    }
    Mask full=bit(t.n)-1;
    for(int k=0;k<int(omit.size());k++)if(multiplicity[k]>1){
        int y=k%t.n;
        Mask can=0;
        for(int z=0;z<t.n;z++){
            Mask room=full^omit[k][z];
            if((room&bit(y)) && countbits(room)>=m)can|=room;
        }
        for(int w=0;w<t.n;w++)if(!(can&bit(w))){
            bad[w]|=bit(y);bad[y]|=bit(w);
        }
    }
    return bad;
}
