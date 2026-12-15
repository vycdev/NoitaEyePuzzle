// Follow-up 7. A single exempt slot is shared among all landings.
// D[r] may include many partners with identical action so far.
U exceptions(U bank,int a)const{
    if(size(bank)>37)return 0;
    U need=0,allow=all;
    for(U u=bank;u;u&=u-1){
        int r=low(u),z=inv[r],anchor=q[r];
        if((D[r]&bit(anchor)) && (bank&bit(z)))need|=bit(z);
        U possible=D[r];
        if(z!=anchor){
            possible=(D[r]&bit(z)?bit(anchor):0) | (D[r]&~bit(z)?bit(z):0);
        }
        if(!(possible&~bank))allow&=possible;
    }
    int excess=a+size(need)-k;
    return excess>1?0:excess==1?allow&need:allow;
}
U allowedLanding(int r,U slots)const{
    int z=inv[r],anchor=q[r];
    if(z==anchor)return slots;
    return (slots&bit(z)?all^bit(z):0) | (slots&bit(anchor)?bit(z):0);
}
bool propagate(U bank,int& a){
    U possible=exceptions(bank,a);
    if(!possible){byD++;return false;}
    for(U u=bank;u;u&=u-1){
        int r=low(u);
        U keep=allowedLanding(r,(all&~bank)|possible);
        if(!narrow(r,keep,a))return false;
    }
    return true;
}
bool complete(U bank,int a){
    U mask=exceptions(bank,a);
    if(!mask){byD++;dead++;return false;}
    int exception=low(mask),count=0;
    for(int r=0;r<n;r++){
        U d=D[r];
        if(bank&bit(r)){
            U keep=allowedLanding(r,(all&~bank)|bit(exception));
            U replay=d;
            for(U j=bank&~bit(exception);j;j&=j-1)replay&=~mov.bad[r][low(j)];
            assert((d&keep)==replay && replay);
            d=replay;
        }
        chosen[r]=d&bit(q[r])?q[r]:low(d);
        count+=chosen[r]!=q[r];
    }
    assert(count<=k && direct(-1,-1));
    marks=count;bankN=size(bank);return true;
}
