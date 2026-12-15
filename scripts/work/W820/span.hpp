// Injected into W732 Scan before the ordinary (per-size) fallback.
bool span(Trace &tr,int i,int count){
    int forced=0, charge=0;
    for(auto &classes:tr.times){
        bool single=false;
        int d=0;
        for(auto &ts:classes){
            if(!rev){
                int lo=p,hi=0;
                for(int t:ts){lo=min(lo,states[i+t]); hi=max(hi,states[i+t]);}
                single |= 2*U(lo)<U(p) && 2*U(hi)>U(p) && (4*U(lo)<U(p) || 4*U(hi)>3*U(p));
                d=max(d,hi-lo);
            }else{
                for(size_t u=0;u<ts.size();u++)for(size_t v=0;v<u;v++){
                    int a=states[i+length-1-ts[u]], b=states[i+length-1-ts[v]];
                    single |= bin(a,2,p,1)!=bin(b,2,p,1) && bin(a,3,p,1)!=bin(b,3,p,1);
                    d=max(d,abs(a-b));
                }
            }
        }
        forced+=single;
        int upper=n;
        if(single) upper=1;
        else if(d){
            if(!rev)upper=min(n,1+(p-1)/d);
            else {
                int l=1,r=n;
                while(l<r){
                    int m=(l+r+1)/2;
                    if(U(m-1)*d<U(p))l=m;else r=m-1;
                }
                upper=l;
            }
        }
        charge+=1000000/upper;
    }
    assert(forced==count);
    return charge>1000000*(*max_element(sizes.begin(),sizes.end()));
}
