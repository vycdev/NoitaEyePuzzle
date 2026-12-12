// A return in the left half at d imposes direction XOR orientation[d]=0.
// Paying for both representatives at d deletes every constraint incident to d.
struct Edge{int d,g,b;};
constexpr int N=320;
M mult,hist[43]={},passing[3]={};
struct Parity {
    vector<Edge> edges;
    M conflict(M deleted){
        int parent[N],label[N]={};
        M via[N]={};
        iota(parent,parent+N,0);
        for(auto [d,g,b]:edges){
            if(deleted&bit(d))continue;
            M path=bit(d);
            int i=d,j=42+g;
            while(parent[i]!=i){path|=via[i]; b^=label[i];i=parent[i];}
            while(parent[j]!=j){path|=via[j]; b^=label[j];j=parent[j];}
            if(i==j){if(b)return path;}
            else{parent[i]=j;label[i]=b;via[i]=path;}
        }
        return 0;
    }
    M propagate(M deleted){
        int values[N];
        fill(values,values+N,-1);
        M path[N]={};
        for(auto it=edges.rbegin();it!=edges.rend();++it){
            if(deleted&bit(it->d)||values[it->d]!=-1)continue;
            values[it->d]=0;
            bool progress=true;
            while(progress){
                progress=false;
                for(auto [d,g,b]:edges){
                    if(deleted&bit(d))continue;
                    int i=d,j=42+g;
                    if(values[i]<0)swap(i,j);
                    if(values[i]<0)continue;
                    if(values[j]<0){
                        values[j]=values[i]^b;
                        path[j]=path[i]|bit(d);
                        progress=true;
                    }else if((values[i]^values[j])!=b)return path[i]|path[j]|bit(d);
                }
            }
        }
        return 0;
    }
    bool solve(M deleted,int slack,bool alt){
        M bad=alt?propagate(deleted):conflict(deleted);
        if(!bad)return true;
        if(!slack)return false;
        while(bad){
            if(solve(deleted|(bad&-bad),slack-1,alt))return true;
            bad&=bad-1;
        }
        return false;
    }
};
#ifndef CHECK_PARITY
void stats(int w,M bank){
    hist[pc(bank)]+=mult;
    Parity mode[3];
    M mask=0;
    for(int p=0;p<9;p++){
        auto a=act[p][roots[p]];
        for(auto &e:panel[p].hits){
            int side=w>>a[e.prev]&1;
            int k=0;
            for(int j:e.last)k+=((w>>a[j])&1)==side;
            int pos=side?82-k:k;
            int d=depth(pos);
            mask|=bit(d);
            if(d==41)continue;
            int ids[]={e.t,panel[p].labels[e.t],p*m+a[e.t]/2};
            for(int l=0;l<3;l++)mode[l].edges.push_back({d,ids[l],pos>41});
        }
    }
    assert(!(mask&~bank));
    for(int l=0;l<3;l++)if(mode[l].solve(0,cap-pc(mask),replay)){
        if(!passing[l]){
            cout<<"W "<<l<<" "<<mask;
            for(int j=0;j<2*m;j++)cout<<" "<<(go[j]+m*((w>>j)&1));
            for(int r:roots)cout<<" "<<r;
            cout<<endl;
        }
        passing[l]+=mult;
    }
}
void summary(){
    for(int i=0;i<43;i++)if(hist[i])cout<<"H "<<i<<" "<<hist[i]<<endl;
    cout<<"P "<<passing[0]<<" "<<passing[1]<<" "<<passing[2]<<endl;
}
#endif
