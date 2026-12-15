// Synthetic witness check inside Solver. Construct groups on demand.
// Unvisited sites may join observed groups or be partitioned at the end.
U observed,permits[N+1];
vector<U> answer;
I startCover=0;
struct CoverLimit {};
int prioritySite(U a)const{
    int best=-1;
    while(a){
        int e=sizeMax(a)-1;
        a^=bit(e);
        if(best<0 || visits[e].size()>visits[best].size())best=e;
    }
    return best;
}
bool completeGroup(U rem,U take,U may,int m,const Row &r){
    tick();
    if(mode==4 && nodes-startCover>250000)throw CoverLimit{};
    for(;;){
        int more=m-countBits(take);
        if(more<0||more>countBits(may))return false;
        if(!more){
            if(!valid(take))return false;
            if(mode==4 && m>1 && countBits(take&observed)<2)return false;
            chosen.push_back(take);
            bool ok=place(rem^take,r);
            chosen.pop_back();
            return ok;
        }
        U force=0,drop=0;
        for(U left=take&observed;left;){
            int e=sizeMax(left)-1;
            left^=bit(e);
            for(auto v:visits[e]){
                // One specified ordinal at a time in this control.
                int q=p[v.id].q[m-1];
                assert(q==p[v.id].upper[m-1]);
                int x=q-countBits(take&v.arc);
                U in=may&v.arc,out=may^in;
                int a=countBits(in),b=countBits(out);
                if(x<0||x>more||x>a||more-x>b)return false;
                if(x==0)drop|=in;
                if(x==a)force|=in;
                if(x==more)drop|=out;
                if(more-x==b)force|=out;
            }
        }
        if(force&drop)return false;
        if(!(force|drop))break;
        take|=force;may&=~(force|drop);
    }
    if(mode==4 && countBits((may|take)&observed)<2)return false;
    int e=prioritySite(may);
    return completeGroup(rem,take|bit(e),may^bit(e),m,r)
        || completeGroup(rem,take,may^bit(e),m,r);
}
bool place(U rem,const Row &r){
    tick();
    if(mode==4 && nodes-startCover>250000)throw CoverLimit{};
    int room=limit-int(chosen.size()),avail=countBits(rem);
    if(room>avail || (room==0 && rem))return false;
    if(!(rem&observed)){
        if(!rem && room)return false;
        answer=chosen;
        for(int i=1;i<room;i++){
            U a=rem&-rem;
            answer.push_back(a);rem^=a;
        }
        if(rem)answer.push_back(rem);
        return true;
    }
    U lower=0;
    for(U left=rem;left;){
        int e=sizeMax(left)-1;
        lower+=weight[sizeMax(r[e])];
        left^=bit(e);
    }
    if(lower>unit*room)return false;
    int e=prioritySite(rem&observed);
    int top=min(avail-room+1,sizeMax(r[e]));
    if(mode==4){
        for(int m=top;m>=2;--m)if(permits[m]&bit(e)){
            U may=(rem&permits[m]&observed)^bit(e);
            if(countBits(may)>=m-1 && completeGroup(rem,bit(e),may,m,r))return true;
        }
    }
    for(int m=2;m<=top;m++)if(permits[m]&bit(e)){
        U may=(rem&permits[m])^bit(e);
        if(completeGroup(rem,bit(e),may,m,r))return true;
    }
    return completeGroup(rem,bit(e),0,1,r);
}
void positive(const Row &r){
    for(int i=0;i<L;i++)cout<<(h[i]+n-(i?h[i-1]:0))%n<<' ';
    if(!stat.fit){
        observed=0;
        for(int m=1;m<=n;m++){
            permits[m]=0;
            for(int e=0;e<n;e++)if(r[e]&bit(m-1))permits[m]|=bit(e);
        }
        for(int e=0;e<n;e++)if(!visits[e].empty())observed|=bit(e);
        startCover=nodes;
        try{
            if(place(all,r)){
                assert(int(answer.size())==limit);
                U covered=0;
                for(U g:answer){
                    assert(g && !(g&covered) && valid(g)); covered|=g;
                }
                assert(covered==all);
                for(int e=0;e<n;e++)for(int i=0;i<limit;i++)if(answer[i]&bit(e))cout<<i<<' ';
                stat.fit++;
            }
        }catch(const CoverLimit&){
            chosen.clear();
        }
    }
    cout<<'\n';
}
