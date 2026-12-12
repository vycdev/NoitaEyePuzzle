// Twice-only Euler census. Reuse W550 graph utilities and edge partitioner.
#define main all_arc_main
#include "../W550/halves.cpp"
#undef main
#include <ctime>
namespace twice {
struct Item { U order[5]; int r,c; };
vector<Item> lists[2];
int bit[32],shift[32],word[32],exclude;
U bef[32],rows5[5],eligible;
int arity;
double cpu(){return double(clock())/CLOCKS_PER_SEC;}

// Read prefix sources in order. From the other end read the tail and
// then reverse sources up to and including the cut vertex.
template<bool back>
void dfs(U left,int v,U live,M seen,int r,int c){
    U choices=left&(back?in[v]:out[v]);
    if(!choices && left) return;
    if(!back && !left) {
        lists[0].push_back({{rows5[0],rows5[1],rows5[2],rows5[3],rows5[4]},r,c});
        return;
    }
    // Per spanning rank store which lower-numbered ranks preceded it.
    if(bit[v]) {
        rows5[word[v]] |= U(seen & (bit[v]-1)) << shift[v];
        seen |= bit[v];
        live |= U(1)<<pc(left);
    } else if(eligible>>v&1) {
        // Both appearances on this side. Remaining appearances can be
        // read directly from the unused edges.
        bool opens=back ? bool(left&out[v]) : bool((choices-1)&choices);
        if(opens){
            bef[v]=U(1)<<pc(left);
            live|=bef[v];
        } else {
            live^=bef[v];
            int younger=pc(live&(bef[v]-1));
            c+=younger;
            r+=pc(live)-younger;
        }
    }
    if(back && !left){
        lists[1].push_back({{rows5[0],rows5[1],rows5[2],rows5[3],rows5[4]},r,c});
    }
    while(choices){
        U b=choices&-choices;
        choices^=b;
        int w=back?A[idx(b)]:B[idx(b)];
        dfs<back>(left^b,w,live,seen,r,c);
    }
    if(bit[v])rows5[word[v]] &= ~(U(bit[v]-1)<<shift[v]);
}
template<int k>
void cross(){
    int pairs=arity*(arity-1)/2;
    for(const auto &x:lists[0])for(const auto &y:lists[1]){
        int d=0;
        for(int j=0;j<k;j++)d+=pc(x.order[j]^y.order[j]);
        ++hist[x.r+y.r+pairs-d][x.c+y.c+d];
    }
}
void compute(U used){
    int lane=0,offset=0;
    arity=0;
    for(U t=eligible;t;t&=t-1){
        int i=idx(t);
        if(pc(out[i]&used)==1){
            if(offset+arity>64) {lane++;offset=0;}
            assert(lane<5);
            word[i]=lane;shift[i]=offset==64?0:offset;offset+=arity;
            bit[i]=1<<arity++;
        }else bit[i]=0;
    }
    lists[0].clear(); lists[1].clear();
    dfs<false>(used,head,0,0,0,0);
    dfs<true>(all^used,tail,0,0,0,0);
    assert(!lists[0].empty()&&!lists[1].empty());
    sizes[0]+=lists[0].size();sizes[1]+=lists[1].size();
    mass+=lists[0].size()*lists[1].size();
    switch(lane){
        case 0:cross<1>();break;
        case 1:cross<2>();break;
        case 2:cross<3>();break;
        case 3:cross<4>();break;
        case 4:cross<5>();break;
    }
}
}
int main(int argc,char **argv){
    using namespace twice;
    cin>>N>>exclude;
    assert(N>=3 && N<=64);
    E=N-1; all=(U(1)<<E)-1;
    int v; cin>>v;
    ++freq[v];head=v;
    for(int i=0;i<E;i++){
        A[i]=v;cin>>v;B[i]=v;
        ++freq[v];out[A[i]]|=U(1)<<i;in[B[i]]|=U(1)<<i;
    }
    tail=v;
    for(int i=0;i<32;i++)if(freq[i]==2 && i!=exclude) eligible|=U(1)<<i;
    int depth=atoi(argv[1]);
    if(argc==2){ // H: one designated cut, not the complete distribution
        assert(0<depth && depth<E);
        compute((U(1)<<depth)-1);
        assert(mass==1);
        for(int i=0;i<650;i++)for(int j=0;j<650;j++)if(hist[i][j])
            cout<<arity<<" "<<i<<" "<<j<<"\n";
        return 0;
    }
    U limit=atoll(argv[2]);
    int shard=atoi(argv[3]),parts=atoi(argv[4]);
    double cap=atof(argv[5]);
    auto layer=partitions(depth);
    for(U i=shard;i<layer.size();i+=parts){
        compute(layer[i]);
        ++groups;
        if(groups%100000==0)cerr<<"groups "<<groups<<" mass "<<mass<<" CPU "<<cpu()<<" elapsed "<<elapsed()<<endl;
        if(groups==limit || (groups%1000==0 && cpu()>=cap))break;
    }
    cout<<layer.size()<<" "<<groups<<" "<<mass<<" "<<sizes[0]<<" "<<sizes[1]<<" "<<elapsed()<<" "<<cpu()<<"\n";
    for(int n=0;n<650;++n)for(int c=0;c<650;++c)if(hist[n][c]) cout<<n<<" "<<c<<" "<<hist[n][c]<<"\n";
}
