// Use W777's rounded generators and independent replay, prefix and fraction types.
#define main unused_777_main
#include "../W777/screen.cpp"
#undef main
#include <random>
using Triple = array<Perm,3>;
using Bases = array<Perm,2>;
using Values = array<Frac,36>;
struct Stream {
    mt19937_64 gen;
    explicit Stream(uint64_t seed):gen(seed){}
    Perm random(int n){
        Perm p=identity();
        for(uint64_t i=n;i>1;--i){
            auto u=gen();
            while(u<(-i)%i) u=gen();
            swap(p[i-1],p[u%i]);
        }
        return p;
    }
};
int index_of(int j,int d,int f){
    return d<4 ? 8*j+2*d+f : 24+4*j+2*(d-4)+f;
}
bool positive(int x,int d){
    return (d<2? x%2==0 : d<4? x<41 : true) != bool(d%2);
}
struct View {
    int width[T]{}, parent[T][9]{}, den=0,n=0;
    u8 glyph[T][9]{};
    bool first[9][T]{};
    View(const Rows& rows,int f) {
        Prefix pref(rows,f);
        int node[9]{};
        for(int t=0;t<T;t++){
            map<pair<int,int>,int> branch;
            for(int i=0;i<9;i++){
                u8 g=rows[i][t+f];
                auto entry=branch.emplace(make_pair(node[i],g),width[t]);
                if(entry.second){
                    parent[t][width[t]]=node[i];
                    glyph[t][width[t]++]=g;
                }
                node[i]=entry.first->second;
                // Replay visits individual panels, deduplicating by direct comparison.
                first[i][t]=true;
                for(int k=0;k<i;k++) if(!memcmp(&rows[i][f],&rows[k][f],t+1)){
                    first[i][t]=false;
                    break;
                }
                assert(first[i][t]==entry.second);
            }
            assert(width[t]==pref.len[t]);
            for(int k=0;k<width[t];k++) assert(glyph[t][k]==pref.g[t][k]);
            den+=width[t]*n;
            n+=width[t];
        }
        assert(den==pref.den && den>0);
    }
};
// First method. Signed permutation powers. Each prefix inherits its parent's walk.
struct Powers {
    Perm p[2*T+1];
    void init(const Perm& S){
        p[T]=identity();
        auto r=inverse(S);
        for(int h=1;h<T;h++) for(int x=0;x<N;x++){
            p[T+h][x]=r[p[T+h-1][x]];
            p[T-h][x]=S[p[T-h+1][x]];
        }
    }
    int score(const View& v,const Perm& pos,int d) const{
        int counts[N]{},tmp[9],h[2][9]{},num=0;
        for(int t=0;t<T;t++){
            for(int k=0;k<v.width[t];k++){
                int x=pos[v.glyph[t][k]], before=h[t%2][v.parent[t][k]];
                int site=p[T+before][x];
                h[1-t%2][k]=before+(positive(x,d)?1:-1);
                tmp[k]=site;
                num+=counts[site];
            }
            for(int k=0;k<v.width[t];k++) counts[tmp[k]]++;
        }
        return num;
    }
};
// Second method. Cache the physical deck for each net number of moves,
// by gathering in one direction and scattering in the other. Track each
// panel separately. Count all pairs, then remove same-clock pairs.
struct Physical {
    Perm loc[2*T+1];
    void init(const Perm& S,const Perm& B){
        Perm up=B,down=B;
        loc[T]=inverse(B);
        for(int i=1;i<T;i++){
            Perm a,b;
            for(int x=0;x<N;x++){
                a[x]=up[S[x]];
                b[S[x]]=down[x];
            }
            for(int x=0;x<N;x++){
                loc[T+i][a[x]]=x;
                loc[T-i][b[x]]=x;
            }
            up=a;down=b;
        }
    }
    int replay(const View& v,const Rows& rows,const Perm& S,const Perm& B,
               int d,int f,bool deep,int& zero) const{
        int total[N]{}, num=0;
        uint8_t tied[T][N]{};
        for(int i=0;i<9;i++){
            int h=T;
            Perm current=B;
            for(int t=0;t<T;t++){
                int g=rows[i][t+f], x=loc[T][g];
                int site=loc[h][g];
                if(v.first[i][t]){
                    total[site]++;
                    num-=tied[t][site]++;
                }
                int delta=d>=4 ? 1 : d>=2 ? (x<=40?1:-1) : 1-2*(x&1);
                if(d&1) delta=-delta;
                if(deep){
                    assert(current[site]==g);
                    Perm next;
                    if(delta==1) for(int r=0;r<N;r++) next[r]=current[S[r]];
                    else for(int r=0;r<N;r++) next[S[r]]=current[r];
                    current=next;
                    if(t>0 && h+delta==T){
                        assert(current==B);
                        zero++;
                    }
                }
                h+=delta;
            }
        }
        for(int c:total) num+=c*(c-1)/2;
        return num;
    }
};

struct Run {
    Rows rows;
    View view[2];
    int returns=0;
    explicit Run(const Rows& data):rows(data),view{View(rows,1),View(rows,3)}{}
    Values score(const Triple& moves,const Bases& bases,bool deep){
        Values res;
        for(int j=0;j<3;j++){
            auto& S=moves[j];
            auto& B=bases[j!=0];
            auto pos=inverse(B);
            Powers pw;
            pw.init(S);
            Physical sim;
            sim.init(S,B);
            for(int d=0;d<6;d++) for(int f:{0,1}){
                int a=pw.score(view[f],pos,d);
                int b=sim.replay(view[f],rows,S,B,d,2*f+1,deep,returns);
                assert(a==b);
                res[index_of(j,d,f)]={a,view[f].den};
            }
        }
        return res;
    }
};
void write_values(const Values& arr){
    for(auto x:arr) cout<<x.a<<" "<<x.b<<" ";
    cout<<"\n";
}
#ifndef W796_LIBRARY
int main(){
    Menu pm=make_menu(START);
    assert(pm==replay_menu(START));
    Triple moves;
    read_exact(moves);
    for(int j=0;j<3;j++) assert(pm[2*j]==moves[j]);
    int n;
    while(fread(&n,sizeof(n),1,stdin)==1){
        assert(n>=0 && n<=1999);
        Rows rows;
        Bases bases;
        uint64_t a,b;
        uint8_t audit;
        read_exact(a); read_exact(b); read_exact(audit);
        read_exact(rows);read_exact(bases);
        Run test(rows);
        auto real=test.score(moves,bases,true);
        write_values(real);
        Stream head(a),other(b);
        for(int arm:{0,1}) for(int draw=0;draw<n;draw++){
            Triple S=moves;
            Bases B=bases;
            if(arm==0){
                auto pi=head.random(74);
                for(int x=0;x<2;x++) for(int i=0;i<N;i++) B[x][i]=bases[x][pi[i]];
            }else{
                for(auto& step:S) step=other.random(N);
            }
            auto values=test.score(S,B,audit || draw==0);
            for(int k=0;k<36;k++) cout<<values[k].a<<" ";
            cout<<"\n";
        }
        cout<<test.returns<<endl;
    }
}
#endif
