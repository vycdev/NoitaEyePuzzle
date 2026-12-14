// Rank n-1 is always the spare. The others have to admit a cover even
// before deciding tag orders. Preserve all supported local orders.
int shrink(Forest &state,int r,int allowed){
    auto [u,f]=state.locate(r);
    int prior=state.dom[u];
    for(int c=0;c<3;c++)if(!(allowed>>perm[f][c]&1))state.dom[u]&=~(1<<c);
    return state.dom[u]==0?-1:prior!=state.dom[u];
}
int shrink(Linear &state,int r,int allowed){
    if(allowed & (allowed-1))return 0;
    bool changed=state.slope[r]!=0;
    if(!state.fix(r,__builtin_ctz(allowed)))return -1;
    return changed;
}

template<typename S> bool filter(S &state,vector<T> const &chosen){
    bool again=true;
    while(again){
        again=false;
        for(auto g:chosen){
            int support[3]={};
            for(auto order:perm){
                S trial=state;
                if(orient(trial,g,order))
                    for(int i=0;i<3;i++)support[i]|=1<<order[i];
            }
            if(!support[0])return false;
            for(int i=0;i<3;i++){
                int result=shrink(state,g[i],support[i]);
                if(result<0)return false;
                again|=result>0;
            }
        }
    }
    return true;
}

template<typename S> bool finish(S const &state,vector<T> const &chosen,size_t pos){
    if(pos==chosen.size())return accept(n-1);
    if((++nodes&255)==0 && now()>deadline)throw Limit{};
    auto a=chosen[pos];
    for(auto order:perm){
        S work=state;
        if(!orient(work,a,order))continue;
        for(int i=0;i<3;i++)tags[a[i]]=order[i];
        if(finish(work,chosen,pos+1))return true;
    }
    return false;
}
template<typename S,bool second> bool update(S &test,Group const &g,vector<T> const &chosen){
    for(auto e:g.eq)if(!test.link(e))return false;
    for(auto b:chosen)
        if(!block<S,second>(test,g.members,b) || !block<S,second>(test,b,g.members))return false;
    return true;
}
template<typename S,bool second> bool fixed_search(S state,vector<int> const &candidates,
        vector<T> &chosen){
    if((nodes++&15)==0 && now()>deadline)throw Limit{};
    if(int(chosen.size())==n/3)return finish(state,chosen,0);
    int counts[N]={};
    vector<int> left;
    for(int id:candidates){
        auto &g=triples[id];
        T a=g.members;
        if(assigned[a[0]]!=-1 || assigned[a[1]]!=-1 || assigned[a[2]]!=-1)continue;
        if(!chosen.empty()){
            S test=state;
            if(!update<S,second>(test,g,chosen) || !possible(test,a))continue;
        }
        left.push_back(id);
        for(int r:a)counts[r]++;
    }
    int pivot=-1;
    for(int z=0;z<n-1;z++){
        int r=second?n-2-z:z;
        if(assigned[r]!=-1)continue;
        if(!counts[r])return false;
        if(pivot<0 || counts[r]<counts[pivot])pivot=r;
    }
    assert(pivot>=0);
    for(int id:left){
        auto &g=triples[id];
        T a=g.members;
        if(find(a.begin(),a.end(),pivot)==a.end())continue;
        S next=state;
        if(!update<S,second>(next,g,chosen))continue;
        for(int r:a)assigned[r]=int(chosen.size());
        chosen.push_back(a);
        if(filter(next,chosen) && fixed_search<S,second>(next,left,chosen))return true;
        chosen.pop_back();
        for(int r:a)assigned[r]=-1;
    }
    return false;
}
