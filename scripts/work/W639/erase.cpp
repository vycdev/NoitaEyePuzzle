#include "base.hpp"
#include <random>

// Small sparse maximum-weight matching with optional unmatched vertices.
// Each new left vertex starts its own Hungarian alternating tree.
constexpr int N=136;
struct Solver {
    int l[N],r[N],nx[N],ny[N],head[N],next[N],w[N],ne;
    int nl,nr,m;
    int u[N],v[N],L[N],R[N];
    int S[N],T[N],ns,nt,sl[N],parent[N],frontier[N],nf;
    void graph(const int *x,const int *y,int n,bool local){
        // Compress tokens and (optionally qualified) glyphs independently.
        static int ix[2048],iy[32*83],tx[2048],ty[32*83],stamp=0;
        stamp++;nl=nr=ne=0;m=n;
        for(int i=0;i<n;i++){
            int a=x[i],b=y[i]+(local?83*(a/64):0);
            if(tx[a]!=stamp){ix[a]=nl;head[nl++]=-1;tx[a]=stamp;}
            if(ty[b]!=stamp){iy[b]=nr++;ty[b]=stamp;}
            int p=l[i]=ix[a],q=r[i]=iy[b];
            int e=head[p];
            while(e!=-1 && ny[e]!=q)e=next[e];
            if(e==-1){
                e=ne++;nx[e]=p;ny[e]=q;w[e]=0;next[e]=head[p];head[p]=e;
            }
            w[e]++;
        }
    }
    void grow(int a){
        S[ns++]=a;
        for(int e=head[a];e!=-1;e=next[e]){
            int b=ny[e],d=u[a]+v[b]-w[e];
            if(d<sl[b]){
                if(sl[b]==N)frontier[nf++]=b;
                sl[b]=d;parent[b]=a;
            }
        }
    }
    void augment(int root){
        int cost=0;
        for(int e=head[root];e!=-1;e=next[e])cost=max(cost,w[e]-v[ny[e]]);
        u[root]=cost;
        if(!cost)return;
        ns=nt=nf=0;
        grow(root);
        int target=-1;
        while(true){
            int d=N,a=-1,b=-1;
            for(int i=0;i<nf;i++){
                int k=frontier[i];
                if(sl[k]>=0 && sl[k]<d){d=sl[k];b=k;if(!d && R[k]<0)break;}
            }
            for(int i=0;i<ns;i++)if(u[S[i]]<d){d=u[S[i]];a=S[i];}
            if(d){
                for(int i=0;i<ns;i++)u[S[i]]-=d;
                for(int i=0;i<nt;i++)v[T[i]]+=d;
                for(int i=0;i<nf;i++)if(sl[frontier[i]]>=0)sl[frontier[i]]-=d;
            }
            if(a>=0){
                target=L[a];L[a]=-1;
                if(target>=0)R[target]=-1;
                break;
            }
            if(R[b]==-1){target=b;break;}
            sl[b]=-1;T[nt++]=b;grow(R[b]);
        }
        while(target>=0){
            int a=parent[target];
            R[target]=a;swap(target,L[a]);
        }
        for(int i=0;i<nf;i++)sl[frontier[i]]=N;
    }
    int solve(){
        fill_n(L,nl,-1);fill_n(R,nr,-1);
        fill_n(v,nr,0);fill_n(sl,nr,N);
        for(int i=0;i<nl;i++)augment(i);
        return accumulate(u,u+nl,0)+accumulate(v,v+nr,0);
    }
    // Independent check from the source positions, no adjacency lists,
    // paths, complementary slackness assumptions or solver edge weights.
    void check(const int *x,const int *y,bool local,int value){
        static int count[N][N];
        int xc[N],yc[N],cost=0,kept=0;
        for(int i=0;i<nl;i++){
            assert(u[i]>=0 && (L[i]<0 || R[L[i]]==i));cost+=u[i];
        }
        for(int i=0;i<nr;i++){assert(v[i]>=0);cost+=v[i];}
        for(int i=0;i<m;i++){
            xc[l[i]]=x[i];yc[r[i]]=y[i]*32+(local?x[i]>>6:0);
            kept+=(L[l[i]]==r[i]);
            ++count[l[i]][r[i]];
        }
        for(int i=0;i<m;i++){
            assert(xc[l[i]]==x[i] && yc[r[i]]==y[i]*32+(local?x[i]>>6:0));
            assert(count[l[i]][r[i]]<=u[l[i]]+v[r[i]]);
            count[l[i]][r[i]]=0;
        }
        // Uniqueness of ids is checked by inverse tables.
        static int ix[2048],iy[83*32];
        for(int i=0;i<nl;i++)ix[xc[i]]=i;
        for(int i=0;i<nr;i++)iy[yc[i]]=i;
        for(int i=0;i<nl;i++)assert(ix[xc[i]]==i);
        for(int i=0;i<nr;i++)assert(iy[yc[i]]==i);
        assert(cost==value && kept==value);
    }
    int loss(const int *x,const V &y,bool local){
        graph(x,y.data(),y.size(),local);
        int value=solve();
        check(x,y.data(),local,value);
        return m-value;
    }
};
Solver g;
void tiny(){
    mt19937 gen(639);
    for(int k=0;k<2000;k++){
        int n=1+gen()%11;
        V x(n),y(n);
        for(int i=0;i<n;i++){x[i]=64*(gen()%3)+gen()%4;y[i]=gen()%5;}
        for(int a=0;a<2;a++){
            int best=n;
            for(int mask=0;mask<(1<<n);mask++){
                bool ok=true;
                for(int i=0;i<n && ok;i++)if(mask>>i&1)
                    for(int j=0;j<i;j++)if(mask>>j&1)
                        if((x[i]==x[j])!=(y[i]==y[j] && (!a || x[i]/64==x[j]/64)))ok=false;
                if(ok)best=min(best,n-__builtin_popcount(mask));
            }
            assert(g.loss(x.data(),y,a)==best);
        }
    }
}
int main(int argc,char **argv){
    assert(argc==2);auto start=Clock::now();
    load();tiny();
    auto &b=books[stoi(argv[1])];
    ofstream out("results/work/W639/erase"+b.lang+".tsv");
    out<<"lang arm panel local windows loss ties runo offset\n";
    for(int a=0;a<4;a++){
        int best[9][2],r0[9][2],s0[9][2],ties[9][2]={},cnt[9]={};
        for(auto &t:best)t[0]=t[1]=N;
        for(int r=0;r<50;r++){
            Run u(b.runs[r]);V t=u.tokens(u.edge(a,b.vowel));
            for(auto &p:b.plants[a])if(p.r==r){
                for(int j=0;j<2;j++)assert(!g.loss(t.data()+p.s,p.y,j));
                V z=p.y;z[p.p]=p.x;
                assert(g.loss(t.data()+p.s,z,0)==1);
                // Merging two ranks in different banks need not conflict locally.
                int reduced=g.loss(t.data()+p.s,z,1);
                bool same=false;
                for(int k=0;k<p.n;k++)if(k!=p.p && t[p.s+k]/64==t[p.s+p.p]/64 &&
                    (p.y[k]==p.y[p.p] || p.y[k]==p.x))same=true;
                assert(reduced==int(same));
                int j=1;
                while(j<p.n && t[p.s+j]/64!=t[p.s+j-1]/64)++j;
                assert(j<p.n);
                z=p.y;
                if(z[j]==z[j-1])z[j]=83-1-(z[j-1]==82);
                else z[j]=z[j-1];
                assert(g.loss(t.data()+p.s,z,1)==1);
            }
            }
        for(int r=0;r<50;r++){
            Run u(b.runs[r]);V t=u.tokens(u.edge(a,b.vowel));
            for(int i=0;i<9;i++){
                auto &y=panel[i];int n=y.size();
                for(int s=0;s+n<=int(t.size());s++){
                    cnt[i]++;
                    int global=g.loss(t.data()+s,y,0);
                    for(int j=0;j<2;j++){
                        int d=j?g.loss(t.data()+s,y,1):global;
                        assert(d<=global);
                        if(d<best[i][j]){
                            best[i][j]=d;r0[i][j]=r+1;s0[i][j]=s;ties[i][j]=0;
                        }
                        if(d==best[i][j])ties[i][j]++;
                    }
                }
            }
        }
        for(int i=0;i<9;i++)for(int j=0;j<2;j++)
            out<<b.lang<<" "<<arms[a]<<" "<<names[i]<<" "<<j<<" "<<cnt[i]<<" "<<best[i][j]<<" "
               <<ties[i][j]<<" "<<r0[i][j]<<" "<<s0[i][j]<<endl;
        cerr<<b.lang<<arms[a]<<" "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds cumulative\n";
    }
}
