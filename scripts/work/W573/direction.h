// Count labelled settings by graph orbit. Reflection fixes the last output bit.
using Wide=__uint128_t;
M mult,hist[43]={},costs[84]={},possible[3]={};
Wide single(int j){return Wide(1)<<j;}
int size83(Wide x){return pc(x)+pc(x>>64);}
void save(int w,int d,int j,int k){
    cout<<"W "<<d<<" "<<j<<" "<<k;
    for(int i=0;i<2*m;i++)cout<<" "<<(go[i]+m*((w>>i)&1));
    for(int r:roots)cout<<" "<<r;
    cout<<endl;
}
void stats(int w,M bank){
    if(!hist[pc(bank)])save(w,pc(bank),-1,-1);
    hist[pc(bank)]+=mult;
    Wide contribution[S][2]={};
    for(int p=0;p<9;p++){
        auto a=act[p][roots[p]];
        for(auto &e:panel[p].hits){
            int r=a[e.t]/2;
            int side=w>>a[e.prev]&1;
            int d=0;
            if(replay){
                for(int j:e.last)d+=((w>>a[j])&1)==side;
                if(side)d=82-d;
            }else{
                for(int j:e.last)d-=w>>a[j]&1;
                d+=side?82:int(e.last.size());
            }
            contribution[r][0]|=single(d);
            contribution[r][1]|=single(82-d);
        }
    }
    int least=84;
    // Simultaneously reversing all read directions reflects the whole bank.
    for(int j=0;j<(1<<(m-1));j++){
        Wide mask=0;
        for(int r=0;r<m;r++)mask|=contribution[r][j>>r&1];
        least=min(least,size83(mask));
    }
    costs[least]+=mult;
    if(least>cap)return;
    possible[0]+=mult;
    // First visits have their own direction bits in the less restricted model.
    bool ok=false,tied=false;
    for(int j=0;j<(1<<(m-1));j++){
        Wide mask=0;
        for(int r=0;r<m;r++)mask|=contribution[r][j>>r&1];
        if(size83(mask)>cap)continue;
        for(int k=0;k<(1<<m);k++){
            if(ok && k!=j)continue;
            Wide points=mask;
            vector<pair<int,int>> gaps;
            for(int p=0;p<9;p++){
                auto a=act[p][roots[p]];
                for(auto &e:panel[p].fresh){
                    int b=0;
                    for(int t:e.last)b+=w>>a[t]&1;
                    int f=int(e.last.size())-b;
                    if(k>>(a[e.t]/2)&1)swap(b,f);
                    if(!(points&(single(83-b)-single(f))))gaps.push_back({82-b,f});
                }
            }
            sort(gaps.begin(),gaps.end());
            for(auto [h,l]:gaps)if(!(points&(single(h+1)-single(l))))points|=single(h);
            if(size83(points)>cap)continue;
            if(!ok&&!possible[1])save(w,size83(points),j,k);
            ok=true;
            if(k==j){
                if(!possible[2])save(w,size83(points),j,k);
                tied=true;break;
            }
        }
        if(tied)break;
    }
    possible[1]+=mult*ok;
    possible[2]+=mult*tied;
}
void summary(){
    for(int i=0;i<43;i++)if(hist[i])cout<<"H "<<i<<" "<<hist[i]<<endl;
    for(int i=0;i<84;i++)if(costs[i])cout<<"R "<<i<<" "<<costs[i]<<endl;
    cout<<"P "<<possible[0]<<" "<<possible[1]<<" "<<possible[2]<<endl;
}
