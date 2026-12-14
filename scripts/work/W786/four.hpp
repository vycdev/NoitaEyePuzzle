// Any four-member pool can be visited as a triple followed by one
// attachment. A singleton may only attach to an already selected triple.
using Mask=unsigned __int128;
struct Restrictions {Mask forbidden[3]={};};
vector<Restrictions> bans;

int possible_tags(const Forest &s,int r){
    auto [x,f]=s.locate(r);
    int m=0;
    for(int u=0;u<3;u++)if(s.dom[x]>>u&1)m|=1<<perm[f][u];
    return m;
}
int possible_tags(const Linear &s,int r){
    return s.slope[r]?7:1<<s.offset[r];
}
template<class S> Restrictions blocked(const S &s){
    Restrictions b;
    for(int r=0;r<n;r++){
        int allowed=possible_tags(s,r);
        for(int c=0;c<3;c++)if(!(allowed>>c&1))b.forbidden[c]|=Mask(1)<<r;
    }
    return b;
}
bool clash(const Restrictions &x,const Restrictions &y){
    return (x.forbidden[0]|y.forbidden[0]) & (x.forbidden[1]|y.forbidden[1])
          & (x.forbidden[2]|y.forbidden[2]);
}
template<class S> bool local_order(const S &s,T a){
    int d0=possible_tags(s,a[0]),d1=possible_tags(s,a[1]),d2=possible_tags(s,a[2]);
    // Hall's condition. Correlated variables are checked in filter upon selection.
    return (d0|d1|d2)==7 && (d0!=d1 || (d0&(d0-1))) &&
           (d1!=d2 || (d1&(d1-1))) && (d0!=d2 || (d0&(d0-1)));
}

template<class S,bool second> bool rectangle(S &test,T a,T b,int u=-1,int v=-1){
    Obs ref;
    for(int i=0;i<3+(u>=0);i++)for(int l=0;l<3+(v>=0);l++){
        Obs o=mat[i<3?a[i]:u][l<3?b[l]:v];
        if(o.r<0)continue;
        if(ref.r>=0 && !test.link(equality<second>(ref,o)))return false;
        ref=o;
    }
    return true;
}
template<class S,bool second> bool extend(S &test,const Group &g,const vector<T> &chosen,int spare){
    for(auto e:g.eq)if(!test.link(e))return false;
    for(int i=0;i<int(chosen.size());i++){
        auto b=chosen[i];
        if(spare>=0 && assigned[spare]==i){
            if(!rectangle<S,second>(test,b,g.members,spare,-1)
               || !rectangle<S,second>(test,g.members,b,-1,spare))return false;
        }else if(!block<S,second>(test,b,g.members) || !block<S,second>(test,g.members,b))return false;
    }
    return local_order(test,g.members);
}

template<class S,bool second> bool attach(S &test,int d,int bucket,const vector<T>&chosen){
    auto a=chosen[bucket];
    if(!rectangle<S,second>(test,a,a,d,d))return false;
    // The full four-member row and column must agree against every other rank.
    for(int z=0;z<n;z++)if(assigned[z]==-1 && z!=d)for(int r:a){
        if(mat[d][z].r>=0 && mat[r][z].r>=0 &&
           !test.link(equality<second>(mat[d][z],mat[r][z])))return false;
        if(mat[z][d].r>=0 && mat[z][r].r>=0 &&
           !test.link(equality<second>(mat[z][d],mat[z][r])))return false;
    }
    for(int i=0;i<int(chosen.size());i++)if(i!=bucket){
        auto b=chosen[i];
        if(!rectangle<S,second>(test,b,a,-1,d) || !rectangle<S,second>(test,a,b,d,-1))return false;
    }
    return true;
}

template<class S> bool finish_four(S const &s,vector<T> const &chosen,size_t pos,int d){
    if(pos==chosen.size())return accept(d);
    if((++nodes&255)==0 && now()>deadline)throw Limit{};
    auto a=chosen[pos];
    for(auto order:perm){
        S work=s;
        if(!orient(work,a,order))continue;
        for(int i=0;i<3;i++)tags[a[i]]=order[i];
        if(finish_four(work,chosen,pos+1,d))return true;
    }
    return false;
}
template<class S,bool second> bool search_four(S state,const vector<int>&ids,vector<T>&chosen,int spare){
    if((nodes++&31)==0 && now()>deadline)throw Limit{};
    if(int(chosen.size())==n/3){
        if(spare<0)spare=int(find(assigned,assigned+n,-1)-assigned);
        return finish_four(state,chosen,0,spare);
    }
    int counts[N]={};
    auto req=blocked(state);
    vector<int> left;
    for(int id:ids){
        T a=triples[id].members;
        if(assigned[a[0]]!=-1 || assigned[a[1]]!=-1 || assigned[a[2]]!=-1)continue;
        if(!chosen.empty()){
            if(clash(req,bans[id]))continue;
            S test=state;
            if(!extend<S,second>(test,triples[id],chosen,spare))continue;
        }
        left.push_back(id);
        for(int r:a)counts[r]++;
    }
    int pivot=-1,empty=0;
    for(int z=0;z<n;z++){
        int r=second?n-1-z:z;
        if(assigned[r]!=-1)continue;
        if(pivot<0 || counts[r]<counts[pivot])pivot=r;
        empty+=counts[r]==0;
    }
    if(empty>int(spare<0))return false;
    if(spare<0)for(int idx=0;idx<int(chosen.size());idx++){
        S next=state;
        if(!attach<S,second>(next,pivot,idx,chosen) || !filter(next,chosen))continue;
        assigned[pivot]=idx;
        if(search_four<S,second>(next,left,chosen,pivot))return true;
        assigned[pivot]=-1;
    }
    for(int id:left){
        auto a=triples[id].members;
        if(find(a.begin(),a.end(),pivot)==a.end())continue;
        S next=state;
        if(!extend<S,second>(next,triples[id],chosen,spare))continue;
        for(int r:a)assigned[r]=int(chosen.size());
        chosen.push_back(a);
        if(filter(next,chosen) && search_four<S,second>(next,left,chosen,spare))return true;
        chosen.pop_back();
        for(int r:a)assigned[r]=-1;
    }
    return false;
}
