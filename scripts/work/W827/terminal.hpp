// Follow-up 6. The one optional change is a single finite-domain variable.
// There is no recursive branch for either of its coordinates.
L leaves=0,probes=0,maxset=0,blocks=0,baseline=0;
Deck chosen;
struct Function{
    U cells[N],slots;
    void add(int x,U mask){
        if(!mask)return;
        if(slots&bit(x))cells[x]|=mask;
        else {slots|=bit(x);cells[x]=mask;}
    }
};
vector<Function> places;
int baseRead[9*T];
int step(int x,int r,int j)const{
    int z=inv[x],u=q[r];
    return z==u?j:z==j?u:z;
}
// Check one column independently via precomputed literal deck destinations.
bool direct(int owner,int partner)const{
    U bank=0,landed=0;
    int coord[9*T];
    for(int e=0;e<int(events.size());e++){
        auto [h,t,g,parent]=events[e];
        int x=pos[g];
        for(int i=0;i<t;i++){
            int r=coord[id[h][i]],j=(r==owner?partner:chosen[r]);
            x=mov.dst[r][x][j];
        }
        coord[e]=x;
        bank|=bit(x);
        landed|=bit(mov.dst[x][x][x==owner?partner:chosen[x]]);
#ifdef OVERLAP
        if(size(bank&landed)>1 || size(bank)>37)return false;
#else
        if(bank&landed)return false;
#endif
    }
    // A surviving column gets a second check from live card contents.
    for(int h=0;h<H;h++){
        Deck d,prev;
        copy_n(b,n,d.begin());
        for(int t=0;t<w[h*T];t++){
            int x=coord[id[h][t]];
            assert(d[x]==w[h*T+t+1]);
            prev=d;
            for(int j=0;j<n;j++)d[j]=prev[s[j]];
            swap(d[q[x]],d[x==owner?partner:chosen[x]]);
        }
    }
    return true;
}
bool plane(int len,int*owner,int*partner,int head,U bank){
    blocks++;
    U row[N]{},endpt[N]{},seen[N]{},landed[N]{};
    U alive=bit(len)-1;
    for(int i=0;i<len;i++){
        row[owner[i]]|=bit(i);
        endpt[partner[i]]|=bit(i);
    }
    auto move=[&](Function&out,int r,int x,U mask){
        int z=inv[x];
        U vary=mask&row[r];
        out.add(step(x,r,chosen[r]),mask&~vary);
        if(!vary)return;
        if(z==q[r]){
            for(;vary;vary&=vary-1){
                int j=low(vary);
                out.add(partner[j],bit(j));
            }
        }else{
            out.add(q[r],vary&endpt[z]);
            out.add(z,vary&~endpt[z]);
        }
    };
#ifdef OVERLAP
    U overlap=0,already[N]{};
    auto flag=[&](int z){
        U hit=seen[z]&landed[z]&~already[z];
        alive&=~(overlap&hit);
        already[z]|=hit;
        overlap|=hit;
    };
#else
    auto flag=[&](int z){alive&=~(landed[z]&seen[z]);};
#endif
    auto record=[&](int r,U mask){
        seen[r]|=mask;
        flag(r);
        Function ends;
        ends.slots=0;move(ends,r,r,mask);
        for(U d=ends.slots;d;d&=d-1){
            int z=low(d);
            landed[z]|=ends.cells[z];
            flag(z);
        }
    };
    for(U u=bank;u;u&=u-1)record(low(u),alive);
#ifndef OVERLAP
    assert(alive==bit(len)-1);
#endif
    Function temp[2];
    for(int e=head;e<int(events.size()) && alive;e++){
        if(read[e]>=0)continue;
        auto [h,t,g,parent]=events[e];
        temp[0].slots=0;temp[0].add(pos[g],alive);
        for(int i=0;i<t;i++){
            auto &a=temp[i%2],&d=temp[1-i%2];d.slots=0;
            int idx=id[h][i];
            for(U vx=a.slots;vx;vx&=vx-1){
                int x=low(vx);
                if(read[idx]>=0)move(d,read[idx],x,a.cells[x]);
                else{
                    auto &prev=places[idx];
                    for(U vr=prev.slots;vr;vr&=vr-1){
                        int r=low(vr);
                        U mask=a.cells[x]&prev.cells[r];
                        if(mask)move(d,r,x,mask);
                    }
                }
            }
        }
        auto &res=places[e],&last=temp[t%2];res.slots=0;
        U total=0;
        for(U vr=last.slots;vr;vr&=vr-1){
            int r=low(vr);
            assert(!(total&last.cells[r]));
            total|=last.cells[r];
            res.add(r,last.cells[r]);
        }
        assert(total==alive);
        for(U vr=res.slots;vr;vr&=vr-1){
            int r=low(vr);record(r,res.cells[r]);
        }
    }
#ifdef OVERLAP
    for(U u=alive;u;u&=u-1){
        int used=0;
        for(int x=0;x<n;x++)used+=bool(seen[x]&bit(low(u)));
        if(used>37)alive&=~bit(low(u));
    }
#endif
    U audit=0;
    for(int i=0;i<len;i++)if(direct(owner[i],partner[i]))audit|=bit(i);
    assert(audit==alive);
    return alive;
}
bool terminal(int head,U bank,int a){
    ++leaves;
    if(!(leaves&8191) && clock()>end)throw Cut{};
    if(places.empty())places.resize(events.size());
    U options[N]{},unsafe=0,used=bank;
    auto touch=[&](int r,int x){
        if(a==k || chosen[r]!=q[r])return;
        int z=inv[x];
        U d=D[r]&(z==q[r]?all:bit(z))&~bit(q[r]);
        assert(d==(D[r]&~mov.usual[r][x]));
        options[r]|=d;
    };
    for(U u=bank;u;u&=u-1){
        int r=low(u);
        unsafe|=bit(mov.dst[r][r][chosen[r]]);
    }
    auto violated=[&](){
#ifdef OVERLAP
        int allowed=1;
        if(size(used)>37)return true;
#else
        int allowed=0;
#endif
        U bad=used&unsafe;
        if(size(bad)<=allowed)return false;
        // An unchanged set of reads needs a direct landing repair in
        // at least one of these distinct slots. One source per slot suffices.
        for(int take=0;take<=allowed;take++){
            int dst=low(bad);bad&=bad-1;
            bool found=false;
            for(U u=used;u;u&=u-1){
                int r=low(u);
                if(mov.dst[r][r][chosen[r]]==dst){
                    touch(r,r);found=true;break;
                }
            }
            assert(found);
        }
        return true;
    };
    bool ok=!violated();
    for(int e=head;ok && e<int(events.size());e++){
        if(read[e]>=0)continue;
        auto [h,t,g,parent]=events[e];
        int x=pos[g];
        for(int i=0;i<t;i++){
            int prev=id[h][i],r=read[prev]>=0?read[prev]:baseRead[prev];
            touch(r,x);
            x=mov.dst[r][x][chosen[r]];
        }
        baseRead[e]=x;
        used|=bit(x);unsafe|=bit(mov.dst[x][x][chosen[x]]);
        ok=!violated();
    }
    if(ok){assert(direct(-1,-1));baseline++;return true;}
    int owner[96],partner[96],len=0,considered=0;
    for(int r=0;r<n;r++){
        for(U u=options[r];u;u&=u-1){
            int j=low(u);
            owner[len]=r;partner[len]=j;
            probes++;len++;considered++;
            if(len==96){
                if(plane(len,owner,partner,head,bank))return true;
                len=0;
            }
        }
    }
    maxset=max<L>(maxset,considered);
    return len && plane(len,owner,partner,head,bank);
}
