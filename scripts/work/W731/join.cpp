#define main dual_app
#include "dual.cpp"
#undef main
#include <memory>

// Compile the joint relation across the change in first-triple arity. Charge
// the number of edges in the surviving digit trie, even for equal children.
struct Charge {
    vector<Node> &dst;
    int &edges;
    bool third,marked=false;
    int first=0,second=0,finals=0;
    template<class T> void candidate(const Node &z,const T &last){
        if(!third)dst.push_back(z);
        else {
            auto n=dst.size();
            last.expand(z,dst,int(n)+LIMIT-edges);
            if(dst.size()==n)return;
            finals+=int(dst.size()-n);
            edges+=int(dst.size()-n);
        }
        if(!marked){marked=true;first++;edges++;}
        second++;
        edges++;
    }
};

inline bool intersects(const Grid &m,int n){
    uint64_t z=0;
    for(int j=0;j<n;j++)z|=m[j];
    return z!=0;
}

// First representation: the column k of each relation is (row_6,x_6).
// Every panel's composed support is a union over its old ranks. At b=0
// only keep common images with a three-way split in the next step.
void cross(const Node &v,Charge &cost,const Relative &a,const Relative &b,const Relative &last){
    int i7=part(v[4],1),i8=part(v[4],2);
    for(int i=0;i<a.words;i++) {
        uint64_t union0=0;
        for(Set d=v[0];d;d&=d-1)union0|=a.allow[0][__builtin_ctz(d)][i];
        uint64_t left=union0&a.allow[7][i7][i]&a.allow[8][i8][i];
        for(;left;left&=left-1){
            int k=64*i+__builtin_ctzll(left);
            cost.marked=false;
            int x7=a.rank[7][i7][k],x8=a.rank[8][i8][k];
            Grid valid{},three{};
            Set xs=a.image(0,v[0],k);
            for(Set m=xs;m;m&=m-1){
                auto &z=b.allow[0][__builtin_ctz(m)];
                for(int j=0;j<b.words;j++)three[j]|=z[j];
            }
            for(int j=0;j<b.words;j++)valid[j]=three[j]&b.allow[7][x7][j]&b.allow[8][x8][j];
            Set mid[3];
            for(int p=3;p<=5 && intersects(valid,b.words);p++){
                Set q=a.image(p,v[p-2],k);
                mid[p-3]=q;
                if(!q){valid.fill(0);break;}
                b.restrict_set(p,q,valid);
            }
            if(!intersects(valid,b.words))continue;
            for(;xs;xs&=xs-1){
                int x=__builtin_ctz(xs);
                for(int j=0;j<b.words;j++){
                    for(auto m=valid[j]&b.allow[0][x][j];m;m&=m-1){
                        int l=j*64+__builtin_ctzll(m);
                        Node z{join3(b.rank[0][x][l],b.rank[1][x][l],b.rank[2][x][l]),
                               b.image(3,mid[0],l),b.image(4,mid[1],l),b.image(5,mid[2],l),
                               join3(0,b.rank[7][x7][l],b.rank[8][x8][l])};
                        cost.candidate(z,last);
                        if(cost.edges>LIMIT)return;
                    }
                }
            }
        }
    }
}

// Second representation: physical forward trials anchored at E5. Enumerate
// the first and second rows, intersect output-shift masks, loop the common
// intermediate letter before the second shift. Work with absolute intermediate
// ranks until after the second event, so the two row offsets are independent.
void cross(const Node &v,Charge &cost,const Absolute &a,const Absolute &b,const Absolute &last){
    for(int r=0;r<a.A;r++){
        Bits left=a.ok[8][r]&a.ok[6][a.row(r,part(v[4],0))]&a.ok[7][a.row(r,part(v[4],1))]&a.options(0,v[0],r);
        for(;left;left&=left-1){
            int s=low(left);
            cost.marked=false;
            int p6=a.next[6][a.row(r,part(v[4],0))][s],p7=a.next[7][a.row(r,part(v[4],1))][s],p8=a.next[8][r][s];
            Set xs=a.many(0,r,v[0],s,0);
            Set mid[3]={};
            for(int j=3;j<6;j++)for(Set u=v[j-2];u;u&=u-1){
                int x=a.next[j][a.row(r,__builtin_ctz(u))][s];
                if(x>=0)mid[j-3]|=rankbit(x);
            }
            // A zero domain can never support a joint pair.
            if(!(mid[0] && mid[1] && mid[2]))continue;
            for(;xs;xs&=xs-1){
                int x=__builtin_ctz(xs);
                for(int h=0;h<b.A;h++) {
                    int u=b.row(h,x);
                    Bits z=b.ok[2][u]&b.ok[0][u]&b.ok[1][u]&b.ok[8][b.row(h,p8)]
                         &b.ok[7][b.row(h,p7)]&b.ok[6][b.row(h,p6)];
                    for(int j=5;j>=3 && z;j--)z&=b.options(j,mid[j-3],h);
                    for(;z;z&=z-1){
                        int f=low(z),off=b.A-b.next[8][b.row(h,p8)][f];
                        Node q{};
                        for(int i=0;i<3;i++){
                            q[0]|=b.one(i,h,x,f,off)<<(5*i);
                            q[i+1]=b.many(i+3,h,mid[i],f,off);
                        }
                        q[4]=join3(b.one(6,h,p6,f,off),b.one(7,h,p7,f,off),0);
                        cost.candidate(q,last);
                        if(cost.edges>LIMIT)return;
                    }
                }
            }
        }
    }
}
template<class T> Result joined(const Case &c,int fork,bool third,vector<int> &bill){
    Set all=rankbit(c.A)-1;
    vector<Node> src{{all,all,all,all,0}},dst;
    Result r;
    auto step=make_unique<T[]>(3);
    for(int t=0;t<int(c.Y[0].size());t++){
        step[0].prepare(c,t,fork);
        dst.clear();
        if(t==fork-1){
            step[1].prepare(c,t+1,fork);
            if(third)step[2].prepare(c,t+2,fork);
            Charge cost{dst,r.edges,third};
            for(const auto &v:src){
                cross(v,cost,step[0],step[1],step[2]);
                if(r.edges>LIMIT){r.edges=LIMIT;r.cap=true;return r;}
            }
            bill={cost.first,cost.second,cost.finals};
            t+=1+third;
        }else{
            for(auto &v:src){
                step[0].expand(v,dst,LIMIT-r.edges);
                if(int(dst.size())>LIMIT-r.edges){r.edges=LIMIT;r.cap=true;return r;}
            }
            r.edges+=int(dst.size());
        }
        sort(dst.begin(),dst.end());
        dst.erase(unique(dst.begin(),dst.end()),dst.end());
        r.widths.push_back(int(dst.size()));
        if(dst.empty())return r;
        r.depth=t+1;
        src.swap(dst);
    }
    r.success=true;
    return r;
}
Result replay_join(const Case &c,int fork,bool third,vector<int> &bill){
    vector<int> second;
    auto a=joined<Relative>(c,fork,third,bill);
    auto b=joined<Absolute>(c,fork,third,second);
    agree(a,b);assert(bill==second);
    return a;
}
void tiny_join(){
    // Two distinct rows, all ordered injections for both. Include a mutation
    // in the first triple at fork, a last-cluster conflict and unrelated data.
    int n=0,sat=0;
    for(int tab=0;tab<36;tab++)for(int k=0;k<216;k++)for(int flip:{0,1,2}) {
        Case c{0,2,3,0,9,{},vector<vector<int>>(9,vector<int>(3)),{}};
        for(int i:{tab%6,tab/6})c.Q.push_back({i%3,(i%3+1+i/3)%3});
        for(int b=0;b<9;b++){
            int old=b<3?1:b>=6?0:b%2;
            for(int t=0,u=k;t<3;t++,u/=6){
                int x=(((!t && b<3)?0:b)+t+tab+(u>>1))%2;
                c.Y[b][t]=(c.Q[(old+u%2)%2][x]+u%6/2)%3;
                old=x;
            }
        }
        int j=flip==1?7:2,t=flip==1?k%3:1;
        c.Y[j][t]=(c.Y[j][t]+flip)%3;
        bool value=brute(c);
        for(bool third:{false,true}){
            vector<int> bill;
            auto r=replay_join(c,1,third,bill);
            assert(!r.cap && value==r.success);
        }
        n++;sat+=value;
    }
    assert(sat<n);
    cerr<<"join tiny "<<n<<" feasible "<<sat<<"\n";
}
int main(int argc,char **argv){
    assert(argc>=2);
    string mode=argv[1];
    if(mode=="tiny"){tiny_join();return 0;}
    Case c; auto begin=chrono::steady_clock::now();
    while(c.read()){
        if(argc>2 && c.id/4%2!=stoi(argv[2]))continue;
        for(bool third:{false,true}){
            vector<int> bill;
            auto r=replay_join(c,4,third,bill);
            cout<<c.id<<' '<<2+third<<' '<<r.status()<<' '<<r.depth<<' '<<r.edges;
            for(auto n:bill)cout<<' '<<n;
            cout<<" |";
            for(auto n:r.widths)cout<<' '<<n;
            cout<<endl;
            if(mode=="plant")assert(r.cap || r.success);
            if(!r.cap)break;
        }
        cerr<<c.id<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<"\n";
    }
}
