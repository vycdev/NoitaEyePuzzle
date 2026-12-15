#define W796_LIBRARY
#include "screen.cpp"
constexpr int L=136;
using Block=array<array<u8,L+1>,9>;
using Score=array<Frac,12>;
struct Marginal {
    struct Event {int i,g;};
    Event nodes[L+1][9];
    int width[L+1]{},den[3]{},weight[2*L+1]{};
    Block rows;
    explicit Marginal(const Block& r):rows(r){
        for(int t=1;t<=L;t++){
            set<vector<u8>> seen;
            for(int i=0;i<9;i++){
                if(rows[i][t]>=N)continue;
                if(seen.emplace(rows[i].begin()+1,rows[i].begin()+t+1).second)
                    nodes[t][width[t]++]={i,rows[i][t]};
            }
        }
        assert(width[1]==1 && width[2]==1);
        for(int i=0;i<3;i++){
            int n=0;
            for(int t=(i==0?1:i==1?3:51);t<=L;t++){
                den[i]+=width[t]*n;
                n+=width[t];
            }
        }
        for(int d=0;d<=2*L;d++)for(int k=2;k<=N;k++) weight[d]+=d%k==0;
    }
    // Start from uniform 1/83. Each additional divisor contributes
    // (83*equal-1)/6806. Three nested windows use the same height origin.
    void compute(const int* delta,Frac* out) const{
        int h[9][L+1];
        for(int i=0;i<9;i++){
            h[i][1]=L;
            for(int t=2;t<=L && rows[i][t]<N;t++)
                h[i][t]=h[i][t-1]+delta[rows[i][t-1]];
        }
        int count[2*L+1]{},lo=L,hi=L;
        int last[N]{},prev[1100],value[1100],n=0;
        int good=0,same=0;
        for(int t=L;t>=1;t--){
            for(int j=0;j<width[t];j++){
                auto [i,g]=nodes[t][j];
                int x=h[i][t];
                lo=min(lo,x);hi=max(hi,x);count[x]++;
                for(int u=last[g];u;u=prev[u])good+=weight[abs(x-value[u])];
                for(int k=0;k<j;k++)same+=weight[abs(x-h[nodes[t][k].i][t])];
            }
            for(int j=0;j<width[t];j++){
                auto [i,g]=nodes[t][j];
                ++n;prev[n]=last[g];value[n]=h[i][t];last[g]=n;
            }
            if(t==1 || t==3 || t==51){
                int all=0;
                for(int a=lo;a<=hi;a++)if(count[a]){
                    all+=count[a]*(count[a]-1)/2*(N-1);
                    for(int b=a+1;b<=hi;b++)all+=count[a]*count[b]*weight[b-a];
                }
                int j=t==1?0:t==3?1:2;
                out[j]={82*den[j]+83*good-all+same,den[j]};
            }
        }
    }
    // Independent divisor sum. Accumulate pairs in matching height
    // residue classes, without a gap table or suffix histograms.
    void replay(const int* delta,const Frac* out) const{
        int64_t total[3]={82*den[0],82*den[1],82*den[2]};
        for(int k=2;k<=83;k++){
            int h[9]{},freq[N]{},same[N][N]{};
            int sum=0;
            int residue[9][L+1]{};
            for(int i=0;i<9;i++)for(int t=2;t<=L && rows[i][t]<N;t++){
                int x=residue[i][t-1]+delta[rows[i][t-1]];
                residue[i][t]=x<0?k-1:x==k?0:x;
            }
            for(int t=L;t>=1;t--){
                for(int j=0;j<width[t];j++){
                    auto [i,g]=nodes[t][j];
                    h[i]=residue[i][t];
                    sum+=83*same[h[i]][g]-freq[h[i]];
                }
                for(int j=0;j<width[t];j++){
                    auto [i,g]=nodes[t][j];
                    same[h[i]][g]++;freq[h[i]]++;
                }
                if(t==51)total[2]+=sum;
                if(t==3)total[1]+=sum;
                if(t==1)total[0]+=sum;
            }
        }
        for(int j=0;j<3;j++)assert(total[j]==out[j].a);
    }
    Score score(const Bases& B,const Perm& pi,bool audit) const{
        Score s;
        for(int b:{0,1})for(int d:{0,1}){
            Perm slot=inverse(B[b]);
            int delta[N],ref[N];
            for(int g=0;g<N;g++){
                int x=slot[pi[g]];
                delta[g]=positive(x,d*2)?1:-1;
                int y=int(find(B[b].begin(),B[b].end(),pi[g])-B[b].begin());
                ref[g]=d==0?2*(y%2)-1:y>=41?1:-1;
            }
            auto out=&s[6*b+3*d];
            compute(delta,out);
            if(audit)replay(ref,out); // sign reversal must agree
        }
        return s;
    }
};
void write(const Score& s){
    for(auto x:s)cout<<x.a<<" ";
    cout<<"\n";
}
#ifndef W796_EMBED
int main(){
    int n;
    while(fread(&n,4,1,stdin)==1){
        uint64_t seed[2];
        Bases base;Block rows;
        read_exact(seed);read_exact(base);read_exact(rows);
        Marginal m(rows);
        auto obs=m.score(base,identity(),true);
        for(int d:m.den)cout<<d<<" ";
        write(obs);
        for(int arm:{0,1}){
            Stream st(seed[arm]);
            for(int i=0;i<n;i++){
                Bases B=base;
                Perm pi=identity();
                if(arm) pi=st.random(83);
                else{
                    auto head=st.random(74);
                    for(int b:{0,1})for(int j=0;j<N;j++)B[b][j]=base[b][head[j]];
                }
                write(m.score(B,pi,n>199 || !i));
            }
        }
        cout.flush();
    }
}
#endif
