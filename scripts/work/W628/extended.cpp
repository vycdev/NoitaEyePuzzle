#define EXTENDED
#include "cover.cpp"
int dummy[L],loss[L],holes[L],weight[L],nr,priority,allowance,deficit;
bool branch(const Domain& available,int d,int left,msk need,msk left4,msk left5,msk* missing,int slack,int misses){
    calls++;
    if(!need)return d==k && !left && !left4 && !left5 && finish();
    int count=__builtin_popcountll(need)+__builtin_popcountll(need>>64);
    if(k-d+left>count)return false;
    int best=L+1,pick=-1;
    msk needed[]={need,left4,left5};
    for(int j=0;j<3;j++)for(msk z=needed[j];z;z&=z-1){
        int v=j*N+first(z),sz=(available&cols[v]).count();
        if(!sz)return false;
        if(sz<best){best=sz;pick=v;}
    }
    for(int p:{5,4,6,7,8,2,3,1,0})for(msk m=missing[p];m;m&=m-1)
        if((available&support[p][first(m)]).none())return false;
    vector<pair<int,int>> opts;
    Domain cand=available&cols[pick];
    for(int i=0;i<n;i++)if(cand[i] && loss[i]<=slack && holes[i]<=misses && (dummy[i]?left>0:d<k)){
        int bias=weight[i];
        if(guidance && gen()%100<guidance)bias+=prefer[i];
        opts.emplace_back(bias+(int)(gen()%100),i);
    }
    sort(opts.rbegin(),opts.rend());
    for(auto [b,h]:opts){
        msk miss[P];
        for(int i=0;i<P;i++)miss[i]=missing[i]&~ok[h][i];
        if(!dummy[h])plan[d]=h;
        if(branch(available&~bad[h],d+1-dummy[h],left-dummy[h],need&~masks[h][0],left4&~masks[h][1],left5&~masks[h][2],miss,slack-loss[h],misses-holes[h]))return true;
        if(calls>=limit)return false;
    }
    return false;
}
int main(){
    int seed,rounds,budget;
    cin>>k>>n>>seed>>rounds>>budget>>guidance>>nr>>allowance>>deficit;gen.seed(seed);
    if(n>L)return 1;
    req[1]=readset();req[2]=readset();
    for(int i=0;i<n;i++){
        full.set(i);
        cin>>dummy[i]>>loss[i]>>holes[i]>>weight[i]>>prefer[i];
        for(int j=0;j<3;j++){
            masks[i][j]=readset();
            for(msk z=masks[i][j];z;z&=z-1)cols[j*N+first(z)].set(i);
        }
    }
    for(int j=0;j<P;j++){
        active[j]=readset();
        for(msk z=active[j];z;z&=z-1)adj[j][first(z)]=readset();
    }
    for(int i=0;i<n;i++){
        for(int j=0;j<3;j++)for(msk z=masks[i][j];z;z&=z-1)bad[i]|=cols[j*N+first(z)];
        if(dummy[i])continue;
        for(int p=0;p<P;p++){
            msk a=active[p];
            for(msk z=masks[i][0]|(p==4?masks[i][1]:p==5?masks[i][2]:0);z;z&=z-1)a&=~adj[p][first(z)];
            ok[i][p]=a;
            for(msk z=a;z;z&=z-1)support[p][first(z)].set(i);
        }
    }
    for(int j=0;j<rounds;j++){
        limit=calls+budget;
        if(branch(full,0,nr,bit(N)-1,req[1],req[2],active,allowance,deficit)){
            for(int i=0;i<k;i++)cout<<plan[i]<<" ";
            cout<<"\n";
            for(int p=0;p<P;p++){for(int z:slots[p])cout<<z<<" ";cout<<"\n";}
            break;
        }
        if(calls<limit)break;
    }
    cerr<<calls<<" "<<leaves<<" stops";
    for(int z:stops)cerr<<" "<<z;
    cerr<<endl;
}
