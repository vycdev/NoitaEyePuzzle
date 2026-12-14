// Capacity relaxation. State vectors are unions, never a choice of new bindings.
// Partition union by history, cost and a checksum of newly charged (rank,bit) pairs.
#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
#include <cstdint>
using namespace std;
using I=int64_t;
using Mask=unsigned __int128;
struct Domain {
    Mask b[2]{}, absent=0;
};
struct Proof {
    int m,n,limit,depth,extra,cap,width,states,length;
    int tab[32][82]{}, bit[82], digest[82][2];
    I calls[11]{};
    vector<int> y;
    vector<Domain> row[2];
    vector<int> index[2];
    I nodes=0,steps=0,visits=0,joins=0,entered=0,leaks=0,hard=0;
    int far=0;
    void add(int k,int cost,int deststate,Domain src,int &count) {
        ++visits;
        int idx=(cost<<width)|deststate;
        Domain &dest=row[k][idx];
        bool active=(dest.b[0]|dest.b[1])!=0;
        if(!active)index[k][count++]=idx;
        else ++joins;
        dest.absent|=src.absent;dest.b[0]|=src.b[0];dest.b[1]|=src.b[1];

    }
    bool relaxed(int j,int start,int e) {
        ++calls[e];
        width=m+e;
        states=1<<width;
        int count=1;
        index[0][0]=start;row[0][start].absent=~Mask(0);
        int lane=0;
        int threshold=(limit-depth)<<width;
        int full=1<<m;
        while(count && j<length) {
            int k=1-lane;
            int size=0;
            int symbol=y[j++];
            steps+=count;
            for(int i=0;i<count;++i) {
                int id=index[lane][i];
                int h=id&(states-1),cost=id>>width;
                int r=tab[full|(h&(full-1))][symbol];
                int next=(h&~(full-1))|((h*2)&(full-1));
                Domain x=row[lane][id];
                row[lane][id]={};
                // Mark the empty-rank union with an out-of-alphabet sentinel.
                x.b[0]|=Mask(1)<<100;
                if(bit[r]>=0) {
                    add(k,cost,next|bit[r],x,size);
                    continue;
                }
                Mask flag=Mask(1)<<r;
                bool fresh=x.absent&flag;
                x.absent&=~flag;
                if(x.b[0]&flag){Domain tmp=x;tmp.b[1]&=~flag;add(k,cost,next,tmp,size);}
                if(x.b[1]&flag){Domain tmp=x;tmp.b[0]&=~flag;add(k,cost,next+1,tmp,size);}
                if(id<threshold && fresh) {
                    Domain a=x;
                    a.b[0]|=flag;a.b[1]&=~flag;x.b[1]|=flag;x.b[0]&=~flag;
                    add(k,cost+1,next^(digest[r][0]&(states-1)),a,size);
                    add(k,cost+1,(next+1)^(digest[r][1]&(states-1)),x,size);
                }
            }
            lane=k;
            count=size;
        }
        far=max(far,j);
        if(count) {
            for(int i=0;i<count;++i)row[lane][index[lane][i]]={};

        }
        return count;
    }

    int walk(int j,int h,int used) {
        if(nodes>=cap)return -1;
        ++nodes;
        if(used==depth) {
            ++entered;
            for(int e=extra;e<=10;e+=2)if(!relaxed(j,h-(1<<m),e))return 0;
            ++leaks;
            return 1;
        }
        int full=1<<m;
        while(j<length) {
            int r=tab[h][y[j++]];
            int base=h<full?h*2:full|((2*h)&(full-1));

            if(bit[r]<0) {
                int any=0;
                for(int b:{0,1}) {
                    bit[r]=b;
                    int rc=walk(j,base|b,used+1);
                    bit[r]=-1;
                    if(rc<0)return rc;
                    any|=rc;
                }
                return any;
            }
            h=base|bit[r];
        }
        ++hard;
        return 1;
    }

    void run() {
        width=m+10;
        assert(depth>=m && depth<=limit && n<=82);
        states=1<<width;
        unsigned seed=725;
        for(auto &pair:digest)for(auto &h:pair) {
            seed=seed*1664525u+1013904223u;
            h=((seed>>16)&1023)<<m;
        }
        for(int i=0;i<2;++i) {
            int sz=states*(1+limit-depth);
            row[i].resize(sz);index[i].resize(sz);
        }
        for(int h=1;h<(2<<m);++h)for(int j=0;j<n;++j)cin>>tab[h][j];
        cin>>length;
        y.resize(length);
        for(int &v:y)cin>>v;
        assert(cin);
        fill(bit,bit+82,-1);
        int rc=walk(0,1,0);
        cout<<rc<<' '<<nodes<<' '<<entered<<' '<<steps<<' '<<visits<<' '<<joins<<' '
            <<leaks<<' '<<hard<<' '<<far;
        for(int i=extra;i<=10;i+=2)cout<<' '<<calls[i];
        cout<<'\n';
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    for(;;) {
        Proof a;
        if(!(cin>>a.m>>a.n>>a.limit>>a.depth>>a.extra>>a.cap))break;
        a.run();
    }
}
