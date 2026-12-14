#include "pairing.hpp"
#include <tuple>
// Each gap is indexed by the cell to its right. Tree cuts are
// represented by the side not containing the component's least vertex.
constexpr int N=136;
struct Forest {
    int par[83],pe[83],depth[83],head[83],dest[2*N],id[2*N],link[2*N],ec;
    M side[N],sig[N],group[83],base[83];
    int rep[N],next[N],first[N];
    V edges,tree,chords,roots;
    int root(int v){return par[v]==v?v:par[v]=root(par[v]);}
    void join(int u,int v,int e){
        dest[ec]=v;id[ec]=e;link[ec]=head[u];head[u]=ec++;
    }
    void dfs(int v,int prev,int e,int h){
        par[v]=prev;pe[v]=e;depth[v]=h;
        M mask=bit(v),val=base[v];
        for(int p=head[v];p>=0;p=link[p])if(dest[p]!=prev){
            dfs(dest[p],v,id[p],h+1);
            mask|=side[id[p]];val^=sig[id[p]];
        }
        if(e>=0){side[e]=mask;sig[e]=val;}
        else for(M q=mask;q;q&=q-1)group[pick(q)]=mask;
    }
    void build(const V &y,const V &br,int s,M all,bool rev){
        int n=y.size();
        iota(par,par+83,0);fill_n(head,83,-1);fill_n(base,83,0);
        edges.clear();chords.clear();roots.clear();tree.clear();ec=0;
        for(int j=1;j<n;j++){
            int i=rev?n-j:j;
            if(br[s+i])continue;
            edges.push_back(i);int a=y[i-1],b=y[i];
            int x=root(a),z=root(b);
            if(x!=z){par[x]=z;join(a,b,i);join(b,a,i);tree.push_back(i);}
            else{
                assert(chords.size()<128);
                sig[i]=bit(chords.size());side[i]=0;chords.push_back(i);
                if(!rev){base[a]^=sig[i];base[b]^=sig[i];}
            }
        }
        // Root each tree at its least label.
        for(M q=all;q;){
            int r=pick(q);dfs(r,-1,-1,0);roots.push_back(r);q^=group[r];
        }
        if(rev){
            reverse(edges.begin(),edges.end());
            // Independent enumeration of the unique path per chord.
            for(int i:chords){
                int a=y[i-1],b=y[i];
                while(a!=b){
                    if(depth[a]<depth[b])swap(a,b);
                    sig[pe[a]]|=sig[i];a=par[a];
                }
            }
        }
        // Normalize cycle columns by first gap in the equivalence class.
        int tab[256]={};
        for(int i:edges){
            unsigned k=((uint64_t(sig[i])^(uint64_t(sig[i]>>64)*37))*11400714819323198485ull)>>56;
            while(tab[k] && sig[tab[k]]!=sig[i])k=(k+1)%256;
            if(!tab[k]){tab[k]=i;first[i]=0;}
            int f=tab[k];rep[i]=f;next[i]=first[f];first[f]=i;
        }
    }
    void compare(const Forest &other)const{
        assert(roots==other.roots && edges==other.edges);
        for(int i:roots)assert(group[i]==other.group[i]);
        for(int i:edges){
            assert(rep[i]==other.rep[i] && bool(sig[i])==bool(other.sig[i]));
            if(!sig[i])assert(side[i]==other.side[i]);
            else assert((side[i]^side[rep[i]])==(other.side[i]^other.side[rep[i]]));
        }
    }
};
struct Pricing {
    Pairing f;
    M freeSet;
    Pricing(const V &y):f(y){
        // Complement of a greedy vertex cover is an independent set in
        // the flag-pair graph. Every such rank needs its own preflag.
        M mask=f.all;freeSet=0;
        while(mask){
            int best=90,x=-1;
            for(M q=mask;q;q&=q-1){
                int i=pick(q),d=sizeOf(mask&f.g[i]);
                if(d<best){best=d;x=i;}
            }
            freeSet|=bit(x);mask&=~(f.g[x]|bit(x));
        }
        for(M q=freeSet;q;q&=q-1)assert(!(f.g[pick(q)]&freeSet));
    }
    int cost(M m){return sizeOf(m)-f.checked(m);}
    bool blocks(M m,int bound)const{
        return sizeOf(m&freeSet)>=bound || sizeOf(m)>=bound+f.total;
    }
};
struct Best {
    int v=90,r=-1,s=-1,i=-1,j=-1;
};
int direct(const V &y,const V &br,int s,int i,int j,Pricing &p){
    M sets[83];for(int u=0;u<83;u++)sets[u]=bit(u);
    for(int k=1;k<int(y.size());k++)if(!br[s+k] && k!=i && k!=j){
        M u=sets[y[k]]|sets[y[k-1]];
        for(M q=u;q;q&=q-1)sets[pick(q)]=u;
    }
    int maxcost=0;
    for(M q=p.f.all;q;){
        M c=sets[pick(q)];q^=c;
        maxcost=max(maxcost,p.cost(c));
    }
    return maxcost;
}
struct Scan {
    Pricing p;
    const V &y;
    Forest f,alt;
    Best best[3];
    Scan(const V &seq):p(seq),y(seq){}
    void process(const V &br,int s,int r){
        f.build(y,br,s,p.f.all,false);
        alt.build(y,br,s,p.f.all,true);f.compare(alt);
        M comps[83];int at[83],count=0;
        for(int v:f.roots){
            M c=f.group[v];comps[count]=c;
            for(M q=c;q;q&=q-1)at[pick(q)]=count;
            ++count;
        }
        // Try only partitions capable of improving the incumbent.
        auto trycut=[&](int i,int j,int a,int b,M x,M z){
            int k=(i>=0)+(j>=0),limit=best[k].v;
            if(p.blocks(x,limit)||p.blocks(z,limit))return;
            M changedA=a<0?0:comps[a]&~x;
            if(b==a)changedA&=~z;
            M changedB=b<0 || b==a?0:comps[b]&~z;
            if(p.blocks(changedA,limit)||p.blocks(changedB,limit))return;
            for(int t=0;t<count;t++)if(t!=a && t!=b && p.blocks(comps[t],limit))return;
            int m=0;
            auto add=[&](M c){if(m<limit && sizeOf(c)>m)m=max(m,p.cost(c));};
            for(M c:{x,z,changedA,changedB})add(c);
            for(int t=0;t<count && m<limit;t++)if(t!=a && t!=b)add(comps[t]);
            if(m>=limit)return;
            assert(m==direct(y,br,s,i,j,p));
            for(int u=k;u<3;u++)if(m<best[u].v)best[u]={m,r,s,i,j};
        };
        trycut(-1,-1,-1,-1,0,0);
        for(int i:f.edges){
            int a=at[y[i]];
            if(!f.sig[i])trycut(i,-1,a,-1,f.side[i],0);
            for(int j=f.next[i];j;j=f.next[j]){
                int b=at[y[j]];
                M x=f.side[i],z=f.side[j];
                if(f.sig[i]){
                    assert(a==b && x!=z);
                    trycut(i,j,a,-1,x^z,0);
                }else{
                    if(x&z){
                        if((x&z)==z)x^=z;
                        else{assert((x&z)==x);z^=x;}
                    }
                    trycut(i,j,a,b,x,z);
                }
            }
        }
    }
};
void tests(){
    mt19937 gen(63908);
    for(int h=0;h<2000;h++){
        V y,br;
        int n=2+gen()%19;
        for(int i=0;i<n;i++){
            int x=gen()%8;
            if(i && x==y.back())x=(x+1)%8;
            y.push_back(x);br.push_back(!(gen()%4));
        }
        Scan scan(y);scan.process(br,0,1);
        int val=direct(y,br,0,-1,-1,scan.p);
        assert(val==scan.best[0].v);
        for(int i=1;i<n;i++)val=min(val,direct(y,br,0,i,-1,scan.p));
        assert(val==scan.best[1].v);
        for(int i=1;i<n;i++)for(int j=1;j<i;j++)val=min(val,direct(y,br,0,i,j,scan.p));
        assert(val==scan.best[2].v);
    }
}
int main(int argc,char **argv){
    assert(argc==2);auto start=Clock::now();
    load();tests();auto &book=books[stoi(argv[1])];
    ofstream out("results/work/W639/breaks"+book.lang+".tsv");
    out<<"lang panel windows budget minL runo start cut1 cut2\n";
    for(int i=0;i<9;i++){
        Scan scan(panel[i]);int n=panel[i].size(),cnt=0;
        for(int r=0;r<50;r++){
            Run t(book.runs[r]);
            for(int s=0;s+n<=int(t.c.size());s++){
                scan.process(t.br,s,r+1);cnt++;
            }
            if(chrono::duration<double>(Clock::now()-start).count()>=900){cerr<<"cap "<<i<<" "<<r<<endl;return 2;}
        }
        for(int k=0;k<3;k++){
            auto z=scan.best[k];
            out<<book.lang<<" "<<names[i]<<" "<<cnt<<" "<<k<<" "<<z.v<<" "<<z.r<<" "<<z.s<<" "<<z.i<<" "<<z.j<<endl;
        }
        cerr<<book.lang<<" "<<names[i]<<" "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds cumulative\n";
    }
}
