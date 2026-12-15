// Two complete traversals for the broader signed menu. Original clocks count
// even when signed clocks agree. Only c1 and c3 with common 2-card header.
#define W796_LIBRARY
#include "screen.cpp"
#include <chrono>
using Time = chrono::steady_clock;
constexpr int NCUT=41*83;
struct Cuts {
    int8_t delta[NCUT][N], reflected[NCUT][N];
    Cuts(){
        for(int i=0;i<NCUT;i++){
            int a=1+i/83,b=i%83;
            for(int x=0;x<N;x++){
                delta[i][x]=(a*x+b)%83<41?1:-1;
                reflected[i][x]=((83-a)*x+123-b)%83<=40?1:-1;
                assert(delta[i][x]==reflected[i][x]);
            }
        }
    }
};
using Four=array<int,4>;
struct Joined {
    int length[50]{},parent[50][9]{},glyph[50][9]{};
    Joined(const Rows& rows){
        int node[9]{};
        for(int t=0;t<50;t++){
            map<pair<int,int>,int> branch;
            for(int i=0;i<9;i++){
                int g=rows[i][t+1];
                auto entry=branch.emplace(make_pair(node[i],g),length[t]);
                if(entry.second){
                    parent[t][length[t]]=node[i];
                    glyph[t][length[t]++]=g;
                }
                node[i]=entry.first->second;
            }
        }
        assert(length[0]==1 && length[1]==1);
    }
};
struct Combined {
    Perm p[101];
    int x[50][9];
    Combined(const Joined& v,const Perm& B,const Perm& S){
        auto pos=inverse(B),inv=inverse(S);
        for(int t=0;t<50;t++) for(int k=0;k<v.length[t];k++) x[t][k]=pos[v.glyph[t][k]];
        p[50]=identity();
        for(int h=1;h<=49;h++) for(int i=0;i<N;i++){
            p[50+h][i]=inv[p[49+h][i]];
            p[50-h][i]=S[p[51-h][i]];
        }
    }
    Four run(const Joined& v,const int8_t* delta) const{
        int u[N]{},w[N]{},h[2][9]{},buf[2][9],opening[2][2];
        int a=0,b=0;
        Four y;
        for(int t=0;t<50;t++){
            for(int k=0;k<v.length[t];k++){
                int j=x[t][k],q=h[t&1][v.parent[t][k]];
                int r=buf[0][k]=p[50+q][j],s=buf[1][k]=p[50-q][j];
                h[1-(t&1)][k]=q+delta[j];
                a+=u[r]; b+=w[s];
            }
            for(int k=0;k<v.length[t];k++){
                u[buf[0][k]]++; w[buf[1][k]]++;
            }
            if(t<=1){
                opening[t][0]=buf[0][0]; opening[t][1]=buf[1][0];
            }
            if(t==47){
                y[0]=a; y[2]=b;
                for(int i=0;i<2;i++){
                    a-=--u[opening[i][0]];
                    b-=--w[opening[i][1]];
                }
            }
        }
        y[1]=a;y[3]=b;
        return y;
    }
};
struct Separate {
    Physical decks;
    Perm slot;
    Separate(const Perm& B,const Perm& S):slot(inverse(B)){
        decks.init(S,B);
    }
    Four replay(const Rows& rows,const View* view,const int8_t* delta) const{
        Four v;
        for(int f:{0,1}){
            int h[9]{},a=0,b=0;
            int up[N]{},down[N]{};
            for(int t=0;t<48;t++){
                int tie1[N]{},tie2[N]{};
                for(int i=0;i<9;i++){
                    int g=rows[i][2*f+1+t];
                    if(view[f].first[i][t]){
                        int r=decks.loc[T+h[i]][g],s=decks.loc[T-h[i]][g];
                        up[r]++; down[s]++;
                        a-=tie1[r]++;
                        b-=tie2[s]++;
                    }
                    h[i]+=delta[slot[g]];
                }
            }
            for(int j=0;j<N;j++){
                a+=up[j]*(up[j]-1)/2;
                b+=down[j]*(down[j]-1)/2;
            }
            v[f]=a; v[2+f]=b;
        }
        return v;
    }
};
struct Result {
    Frac top;
    int j=0,i=0,d=0,ties=0;
    uint64_t sum=0;
    void print() const{
        cout<<top.a<<" "<<top.b<<" "<<j<<" "<<i<<" "<<d<<" "<<ties<<" "<<sum<<endl;
    }
};
struct Full {
    Rows rows;
    Joined joined;
    View view[2];
    explicit Full(const Rows& r):rows(r),joined(rows),view{View(rows,1),View(rows,3)}{}
    Result score(const Cuts& cuts,const Triple& moves,const Bases& bases) const{
        Result best;
        for(int j=0;j<3;j++){
            auto& B=bases[j!=0];
            auto& S=moves[j];
            Combined fast(joined,B,S);
            Separate slow(B,S);
            for(int i=0;i<NCUT;i++){
                auto counts=fast.run(joined,cuts.delta[i]);
                assert(counts==slow.replay(rows,view,cuts.reflected[i]));
                for(int d=0;d<4;d++){
                    Frac val{counts[d],view[d%2].den};
                    if(best.top<val){
                        best.top=val;best.j=j;best.i=i;best.d=d;best.ties=0;
                    }
                    best.ties+=!(val<best.top);
                    best.sum+=counts[d];
                }
            }
        }
        return best;
    }
};
int main(){
    Cuts cuts;
    Triple moves;
    read_exact(moves);
    u8 arm;
    while(fread(&arm,1,1,stdin)==1){
        uint64_t seed;
        Rows rows;
        Bases bases;
        int n,stop;
        read_exact(seed);read_exact(n);read_exact(stop);read_exact(rows);read_exact(bases);
        Full scan(rows);
        auto real=scan.score(cuts,moves,bases);
        real.print();
        int ge=0;
        Stream stream(seed);
        for(int i=0;i<n;i++){
            Triple S=moves;
            Bases B=bases;
            if(arm==0){
                auto pi=stream.random(74);
                for(int b:{0,1}) for(int x=0;x<N;x++) B[b][x]=bases[b][pi[x]];
            }else if(arm==1){
                for(auto& step:S) step=stream.random(N);
            }else{
                uint64_t r=P-1,u=stream.gen();
                while(u<(-r)%r)u=stream.gen();
                i64 root=1+u%r;
                auto menu=make_menu(root);
                assert(menu==replay_menu(root));
                for(int j=0;j<3;j++) S[j]=menu[2*j];
            }
            auto draw=scan.score(cuts,S,B);
            draw.print();
            if(!(draw.top<real.top) && ++ge==stop) break;
        }
    }
}
