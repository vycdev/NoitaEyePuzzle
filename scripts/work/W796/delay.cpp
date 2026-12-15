#define W796_LIBRARY
#include "screen.cpp"
#include <chrono>
// Original zero-based stream. D9: 9..65544. D: 82..65618.
constexpr int LO=9,HI=65618;
using Eight=array<int,8>;
struct Cycle {
    u8 list[101*83];
    int at[83];
    explicit Cycle(const Perm& s){
        bool seen[N]{};
        int w=49;
        for(int i=0;i<N;i++) if(!seen[i]){
            int k=i,lo=w;
            do{
                seen[k]=true;
                at[k]=w;
                list[w++]=k;
                k=s[k];
            }while(k!=i);
            int n=w-lo;
            for(int j=0;j<49;j++){
                list[lo-1-j]=list[lo-1-j+n];
                list[w+j]=list[w+j-n];
            }
            w+=98;
        }
    }
};
struct Paths {
    struct Event {int x,h;};
    Event nodes[2][50][9];
    int size[50]{};
    Paths(const Rows& rows,const Perm& B){
        auto pos=inverse(B);
        set<vector<u8>> seen;
        for(auto& row:rows){
            int h[2]{};
            vector<u8> seq;
            for(int t=0;t<50;t++){
                seq.push_back(row[t+1]);
                int x=pos[seq.back()];
                if(seen.insert(seq).second){
                    int j=size[t]++;
                    for(int d:{0,1}) nodes[d][t][j]={x,h[d]};
                }
                h[0]+=x%2?-1:1;
                h[1]+=x<41?1:-1;
            }
        }
        assert(size[0]==1 && size[1]==1);
    }
    // Both signs and both frames for a partition. Drop the shared two
    // initial clocks, whose only later effect is a common power shift.
    void score(const Cycle& ring,int d,int* out) const{
        int u[N]{},v[N]{},one=0,two=0;
        int first[2][2]{};
        for(int t=0;t<50;t++){
            int aa[9],bb[9];
            for(int i=0;i<size[t];i++){
                auto node=nodes[d][t][i];
                int x=ring.at[node.x];
                aa[i]=ring.list[x-node.h];bb[i]=ring.list[x+node.h];
                one+=u[aa[i]];two+=v[bb[i]];
            }
            for(int i=0;i<size[t];i++){
                ++u[aa[i]]; ++v[bb[i]];
            }
            if(t<2){
                first[t][0]=aa[0];first[t][1]=bb[0];
            }
            if(t==47){
                out[0]=one;out[2]=two;
                for(int i=0;i<2;i++){
                    one-=--u[first[i][0]];
                    two-=--v[first[i][1]];
                }
            }
        }
        out[1]=one;out[3]=two;
    }
};
struct Walks {
    struct Point { int x,h; };
    Point events[2][2][432];
    int end[2][T]{},maxh=0;
    Walks(const Rows& rows,const Perm& B,const View* view){
        for(int f:{0,1}){
            int w=0;
            for(int t=0;t<T;t++){
                for(int i=0;i<9;i++) if(view[f].first[i][t]){
                    int x=0,h[2]{};
                    for(int j=0;j<=t;j++){
                        int g=rows[i][2*f+1+j];
                        x=int(find(B.begin(),B.end(),g)-B.begin());
                        if(j<t){
                            h[0]+=1-2*(x&1);
                            h[1]+=x<=40?1:-1;
                        }
                    }
                    for(int d:{0,1}){
                        events[d][f][w]={x,h[d]};
                        maxh=max(maxh,abs(h[d]));
                    }
                    w++;
                }
                end[f][t]=w;
            }
        }
    }
    // Separate frames, all pairs minus same clock, physical slot maps.
    void check(const Perm* powerTable,int d,int f,const int* expected) const{
        int up[N]{},down[N]{},a=0,b=0;
        int w=0;
        for(int t=0;t<T;t++){
            u8 same1[N]{},same2[N]{};
            for(;w<end[f][t];w++){
                auto point=events[d][f][w];
                int u=powerTable[point.h][point.x],v=powerTable[-point.h][point.x];
                ++up[u]; ++down[v];
                a-=same1[u]++; b-=same2[v]++;
            }
        }
        for(int i=0;i<N;i++){
            a+=up[i]*(up[i]-1)/2;
            b+=down[i]*(down[i]-1)/2;
        }
        assert(a==expected[f] && b==expected[f+2]);
    }
};
struct Scan {
    Rows rows;
    Bases bases;
    View view[2];
    Paths paths[2];
    Walks walk[2];
    Scan(const Rows& r,const Bases& B):rows(r),bases(B),view{View(rows,1),View(rows,3)},
        paths{Paths(rows,B[0]),Paths(rows,B[1])},
        walk{Walks(rows,B[0],view),Walks(rows,B[1],view)}{}
    void execute(int arm,uint64_t seed){
        Stream rand(seed);
        uint64_t size=P-1,u=rand.gen();
        while(u<(-size)%size) u=rand.gen();
        i64 root=arm==2?1+u%size:START;
        vector<i64> forward(HI+83),backward(HI+83);
        forward[0]=root;
        for(int i=1;i<=HI+82;i++) forward[i]=forward[i-1]*M%P;
        backward[HI+82]=root*power(HI+82)%P;
        i64 undo=power(P-2);
        for(int i=HI+82;i>0;i--) backward[i-1]=backward[i]*undo%P;
        assert(forward==backward);
        int mh=max(walk[0].maxh,walk[1].maxh);
        int visits=0,large=0,ties=0,checked=0;
        uint64_t sum=0;
        Frac top;
        set<Perm> aliases;
        for(int offset=LO;offset<=HI;offset++){
            Perm S=identity(),r=identity();
            if(arm==1){
                S=rand.random(N);
                r=inverse(S);
            }else{
                for(int i=82;i>=1;i--){
                    i64 x=forward[offset+83-i]*i;
                    swap(S[i],S[(x+P/2)/P]);
                }
                for(int i=1;i<=82;i++){
                    i64 y=backward[offset+83-i]*i;
                    swap(r[i],r[(2*y/P+1)/2]);
                }
                assert(inverse(S)==r);
            }
            if(arm==3) aliases.insert(min(S,r));
            Cycle ring(S);
            Perm storage[2*T+1];
            Perm* tab=storage+T;
            tab[0]=identity();
            for(int h=1;h<=mh;h++) for(int x=0;x<N;x++){
                tab[h][x]=r[tab[h-1][x]];
                tab[-h][x]=S[tab[1-h][x]];
            }
            for(int b:{0,1}){
                if(b==0?offset>65544:offset<82) continue;
                Eight counts;
                for(int d:{0,1}){
                    int* out=counts.data()+4*d;
                    paths[b].score(ring,d,out);
                    for(int f:{0,1})walk[b].check(tab,d,f,out);
                }
                bool sample=offset%8192==0 || offset==9 || offset==82 ||
                            offset==83 || offset==65544 || offset==65545 || offset==HI;
                if(sample){
                    Physical check;
                    check.init(S,bases[b]);
                    int zero=0;
                    for(int k=0;k<8;k++){
                        int f=k%2;
                        int y=check.replay(view[f],rows,S,bases[b],k/2,1+2*f,true,zero);
                        assert(y==counts[k]);
                        checked++;
                    }
                }
                for(int i=0;i<8;i++){
                    Frac val{counts[i],view[i%2].den};
                    if(top<val){top=val;ties=0;}
                    ties+=!(val<top);
                    large+=50*val.a>=val.b;
                    sum+=val.a;visits++;
                }
            }
        }
        assert(visits==1048584);
        cout<<top.a<<" "<<top.b<<" "<<ties<<" "<<large<<" "<<sum<<" "<<checked<<" "<<aliases.size()<<endl;
    }
};
int main(){
    Rows rows; Bases B;
    read_exact(rows);read_exact(B);
    int arm;
    while(fread(&arm,4,1,stdin)==1){
        uint64_t seed;read_exact(seed);
        Bases decks=B;
        if(arm==0){
            auto pi=Stream(seed).random(74);
            for(int b:{0,1}) for(int i=0;i<N;i++)decks[b][i]=B[b][pi[i]];
        }
        Scan scan(rows,decks);
        scan.execute(arm,seed);
    }
}
