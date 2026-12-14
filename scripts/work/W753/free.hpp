// Follow-up 5. Included inside Search. Mode 0 is an independent chart per
// ordinal, mode 1 carries all normalized letter differences across ordinals.
bool openA(Pos at,int w,Bits used) {
    if(at==tr->len) return true;
    if(survey && !seen.insert(at).second) return false;
    touch(w);
    Bits viable=(Bits(1)<<82)-1;
    constexpr int order[]={0,6,3,4,5,1,7,2,8};
    for(int i:order) {
        int p=at[i],n=tr->len[i];
        if(n-p<37) continue;
        int j=clockLaw==0?p:(clockLaw==1?p-w:0);
        Bits seen=0;
        // Full chunks followed by the exact first 37 distinct threshold.
        for(int t=0;t<36;t++) seen|=bits[(*mask)[j++][tr->y[i][p++]]];
        int size=weight(seen);
        for(;p<n;p++,j++) {
            Bits x=bits[(*mask)[j][tr->y[i][p]]];
            if(!(x&seen)) {
                seen|=x;
                if(++size==37) {
                    viable&=seen;
                    break;
                }
            }
        }
        if(!viable) return false;
    }
    while(viable) {
        int b=low(viable);
        viable&=viable-1;
        Bits u=used;
        Pos after=at;
        bool legal=true;
        for(int i:order) {
            int p=at[i], c=clockLaw==2?0:(clockLaw==1?p-w:p);
            while(p<tr->len[i]) {
                int z=(*mask)[c++][tr->y[i][p++]];
                if(z==b) break;
                u |= bits[mode?(z+82-b)%82:z];
            }
            if(weight(u)>36) {legal=false; break;}
            after[i]=p;
        }
        if(legal && openA(after,w+1,mode?u:0)) return true;
    }
    return false;
}

// For each candidate, store only the alphabet it needs so far. A residue
// not encountered on a short suffix takes that whole suffix as letters.
bool openB(Pos at,int w,Bits used) {
    if(at==tr->len) return true;
    if(survey && !seen.insert(at).second) return false;
    touch(w);
    Bits req[82];
    fill_n(req,82,used);
    uint8_t end[9][82];
    Bits live=(Bits(1)<<82)-1;
    constexpr int order[]={8,2,5,4,3,7,1,6,0};
    for(int i:order) {
        if(at[i]==tr->len[i]) continue;
        Bits prefix=0, pending=live;
        int size=0;
        for(int p=at[i];pending && p<tr->len[i];p++) {
            int j=clockLaw==0?p:(clockLaw==1?p-w:p-at[i]);
            int b=(*mask)[j][tr->y[i][p]];
            Bits x=bits[b];
            if(prefix&x) continue;
            if(pending&x) {
                pending^=x;
                // Normalize so delimiter code is 0 by rotating the prefix.
                req[b]|=mode ? ((prefix>>b)|((prefix&((Bits(1)<<b)-1))<<(82-b))) : prefix;
                if(weight(req[b])>36) live^=x;
                else end[i][b]=p+1;
            }
            prefix|=x;
            if(++size>36) {
                live&=~pending;
                pending=0;
            }
        }
        while(pending) {
            int b=low(pending);
            pending&=pending-1;
            req[b]|=mode ? ((prefix>>b)|((prefix&((Bits(1)<<b)-1))<<(82-b))) : prefix;
            if(weight(req[b])>36) live^=bits[b];
            else end[i][b]=tr->len[i];
        }
        if(!live) return false;
    }
    while(live) {
        int b=low(live);
        live&=live-1;
        Pos after=at;
        for(int i=0;i<9;i++) if(at[i]<tr->len[i]) after[i]=end[i][b];
        if(openB(after,w+1,mode?req[b]:0)) return true;
    }
    return false;
}
