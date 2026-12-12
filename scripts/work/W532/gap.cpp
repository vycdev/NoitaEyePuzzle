#include "common.hpp"
Data d;
struct Diagonal {
    B last[9][83],cost[136],queue[136];
    int lo,l,r;
    void reset(int j){
        for(auto& row:last)fill_n(row,83,0);
        lo=j; cost[j]=j;
        l=0;r=1;queue[0]=j;
    }
};
// At grid vertex (i,j) store the minimum cost to end here after consuming
// glyphs [0,j) and an arbitrary suffix of source [0,i). An edit or free
// initial choice of start is followed by a possibly empty clean stretch.
template<bool backward>
int solve(const vector<B>& x,const B* y,int n,const Book& k,int m){
    Diagonal ds[136];
    int N=n+1,L=int(x.size());
    B f[2][136];
    int letter[9][40]={};
    for(int j=0;j<=n;++j){
        ds[(N-j)%N].reset(j);
        f[0][j]=j;
    }
    int answer=n,phase=0,base=0;
    for(int i=1;i<=L;++i){
        if(++base==N)base=0;
        ds[base].reset(0);
        B* cur=f[i&1];
        B* prior=f[(i-1)&1];
        cur[0]=0;
        B c=x[backward?L-i:i-1];
        // Reversing the source requires an inclusive suffix count.
        if(backward)phase=(phase+k.vowel[c])%m;
        int dist=i-letter[phase][c];
        if(!letter[phase][c])dist=N;
        letter[phase][c]=i;
        int index=base;
        for(int j=1;j<=n;++j){
            if(--index<0)index=n;
            Diagonal& a=ds[index];
            B g=y[backward?n-j:j-1];
            int u=max(0,j-dist),v=a.last[phase][g];
            if(u!=v)a.lo=max(a.lo,max(u,v));
            a.last[phase][g]=j;
            // Last step before the clean stretch consumes x, y or both.
            int edit=1+min(min(prior[j],cur[j-1]),prior[j-1]);
            a.cost[j]=edit;
            if(backward){
                // Independently use monotonicity on the reverse grid, checked
                // on every vertex. The cheapest possible start is the first.
                assert(a.cost[j-1]<=edit);
                cur[j]=a.cost[a.lo];
            }else{
                // General sliding range minimum without assuming monotonicity.
                while(a.r>a.l&&a.cost[a.queue[a.r-1]]>=edit)--a.r;
                a.queue[a.r++]=j;
                while(a.queue[a.l]<a.lo)++a.l;
                cur[j]=a.cost[a.queue[a.l]];
            }
        }
        if(!backward)phase=(phase+k.vowel[c])%m;
        answer=min(answer,int(cur[n]));
    }
    return answer;
}
// Independent small reference DP enumerates every possible final clean
// suffix at every vertex, testing every pair in it directly.
int reference(const vector<B>& x,const B* y,int n,const Book& k,int m){
    int L=int(x.size()),p[10]={},f[10][10]={};
    for(int i=0;i<L;++i)p[i+1]=p[i]+k.vowel[x[i]];
    int ans=n;
    for(int i=0;i<=L;++i){
        for(int j=1;j<=n;++j){
            int best=n;
            for(int h=0;h<=min(i,j);++h){
                int a=i-h,b=j-h;
                bool ok=true;
                for(int u=0;u<h;++u)for(int v=0;v<u;++v)
                    if((p[a+u]-p[a+v])%m==0&&(x[a+u]==x[a+v])!=(y[b+u]==y[b+v]))ok=false;
                if(!ok)continue;
                if(!b){best=0;break;}
                best=min(best,1+f[a][b-1]);
                if(a)best=min(best,1+min(f[a-1][b],f[a-1][b-1]));
            }
            f[i][j]=best;
        }
        ans=min(ans,f[i][n]);
    }
    return ans;
}
int main(){
    elapsed();
    Book toy{};
    toy.vowel[0]=1;
    int tests=0;
    for(int a=2;a<128;++a)for(int b=2;b<128;++b)for(int m=2;m<=4;++m){
        vector<B> x,y;
        for(int i=a;i>1;i>>=1)x.push_back(i&1);
        for(int j=b;j>1;j>>=1)y.push_back(j&1);
        int n=int(y.size()),cost=reference(x,y.data(),n,toy,m);
        assert(solve<false>(x,y.data(),n,toy,m)==cost);
        assert(solve<true>(x,y.data(),n,toy,m)==cost);
        ++tests;
    }
    cout<<"tests "<<tests<<endl;
    ofstream s(out+"gap.csv");
    s<<"lang,m,panel,min,runo,tied_runos\n";
    for(auto& k:d.books)for(int m=2;m<=9;++m){
        for(int b=0;b<9;++b){
            int best=999,r=0,ties=0;
            auto y=d.wire[0][b].data();
            for(int i=0;i<50;++i){
                auto& z=k.runs[i];
                auto v=solve<false>(z,y,d.len[b],k,m);
                assert(v==solve<true>(z,y,d.len[b],k,m));
                if(v<best){best=v;r=i+1;ties=0;}
                ties+=v==best;
            }
            s<<k.lang<<","<<m<<","<<b<<","<<best<<","<<r<<","<<ties<<endl;
        }
        cout<<k.lang<<" "<<m<<" "<<elapsed()<<endl;
    }
}
