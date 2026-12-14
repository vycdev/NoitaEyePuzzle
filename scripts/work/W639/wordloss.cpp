#include "base.hpp"
#include <random>
using Mask=unsigned __int128;
constexpr int B=128;
Mask bit(int i){return Mask(1)<<i;}
int pick(Mask x){
    assert(x);
    auto l=(unsigned long long)x;
    return l?__builtin_ctzll(l):64+__builtin_ctzll(x>>64);
}
int sizeOf(Mask x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Graph {
    Mask ban[B],all;
    int n;
    void clear(int k){n=k;all=0;for(int i=0;i<k;i++)ban[i]=bit(i);}
    void reject(int i,int j){ban[i]|=bit(j);ban[j]|=bit(i);}
    // Lower bound on deletions via greedy partition into cliques.
    // Recheck each group from the second conflict matrix.
    int cover(Mask p,const Graph &other)const{
        int groups=0;
        while(p){
            Mask candidate=p,group=0;
            while(candidate){
                int i=pick(candidate);
                assert((other.ban[i]&group)==group);
                group|=bit(i);p^=bit(i);candidate&=ban[i]&p;
            }
            groups++;
        }
        return groups;
    }
    // Maximum independent set. Enter each colour in reverse order,
    // allowing its index to bound the number of possible additions.
    void expand(Mask p,Mask chosen,Mask &best)const{
        if(!p){
            if(sizeOf(chosen)>sizeOf(best))best=chosen;
            return;
        }
        int order[B],colour[B],k=0,c=0;
        Mask left=p;
        while(left){
            c++;
            Mask q=left;
            while(q){
                int j=pick(q);left^=bit(j);q&=ban[j]&left;
                order[k]=j;colour[k++]=c;
            }
        }
        while(k){
            --k;
            if(sizeOf(chosen)+colour[k]<=sizeOf(best))break;
            int i=order[k];p^=bit(i);
            expand(p&~ban[i],chosen|bit(i),best);
        }
    }
    // Independent decision check. Branch on a maximum-degree vertex
    // after peeling leaves, and bound by a disjoint packing of conflicts.
    bool possible(Mask p,int need)const{
        while(need>0){
            if(sizeOf(p)<need)return false;
            int best=0,i=-1;
            for(Mask q=p;q;q&=q-1){
                int j=pick(q),d=sizeOf(p&ban[j]);
                if(d<=2){i=j;best=d;break;}
                if(d>best){i=j;best=d;}
            }
            if(best<=2){p&=~ban[i];need--;continue;}
            Mask rem=p;
            int upper=sizeOf(p);
            while(rem){
                int j=pick(rem);rem^=bit(j);
                Mask q=rem&ban[j];
                if(q){
                    rem^=bit(pick(q));
                    if(--upper<need)return false;
                }
            }
            if(possible(p&~ban[i],need-1))return true;
            p^=bit(i);
        }
        return true;
    }
    int loss(int words,int incumbent,const Graph &other)const{
        assert(other.all==all);
        for(int i=0;i<n;i++)assert(ban[i]==other.ban[i]);
        int bound=cover(all,other);
        if(words-bound>=incumbent)return incumbent;
        // Exchange a dominated phase for the alternative of its own word.
        Mask keep=all;
        for(int i=0;i<n;i+=2)if((keep&(Mask(3)<<i))==(Mask(3)<<i)){
            if(!(ban[i]&keep&~ban[i+1]))keep^=bit(i+1);
            else if(!(ban[i+1]&keep&~ban[i]))keep^=bit(i);
        }
        Mask best=0;expand(keep,0,best);
        assert(!(best&~other.all));
        for(Mask q=best;q;q&=q-1)assert((other.ban[pick(q)]&best)==bit(pick(q)));
        int value=sizeOf(best);
        assert(value<=bound);
        if(value<bound)assert(!other.possible(keep,value+1));
        return min(incumbent,words-value);
    }
};
struct Tape {
    V t[2],edge;
    const Run &u;
    Tape(const Run &r,int a,const V &v):edge(r.edge(a,v)),u(r){
        for(int p=0;p<2;p++){
            int flag=0;
            for(int j=0;j<int(r.c.size());j++){
                flag=r.br[j]?p:(r.c[j]==r.c[j-1]?1-flag:0);
                t[p].push_back(r.c[j]*2+flag);
                // Independent leading-run flag from the full left context.
                int l=j;
                while(!r.br[l] && r.c[l-1]==r.c[j])l--;
                assert(flag==((j-l+p*r.br[l])&1));
            }
        }
    }
};
struct Instance {
    Graph g,h;
    int a[64],b[64],bank[64],k;
    Mask ranks[64],intersect[64];
    int p0[136],p1[136];
    void make(const Tape &t,int s,const V &y){
        k=0;
        Mask seen[83]={};
        for(int j=0;j<int(y.size());j++){
            if(j==0 || t.u.br[s+j]){
                assert(k<64);
                bank[k]=t.edge[s+j];a[k]=j;ranks[k]=intersect[k]=0;k++;
            }
            int i=k-1;
            b[i]=j+1;ranks[i]|=bit(y[j]);
            intersect[i]|=seen[y[j]];seen[y[j]]|=bit(i);
            p0[j]=t.t[0][s+j];p1[j]=t.t[1][s+j];
        }
        g.clear(2*k);h.clear(2*k);
        // Build forward/reverse binding tables per option, and an
        // independent set of pairwise incompatibilities for the same graph.
        int left[128][64],right[128][83];
        for(int i=0;i<k;i++){
            g.reject(2*i,2*i+1);h.reject(2*i,2*i+1);
            for(int f=0;f<2;f++){
                int v=2*i+f,*x=f?p1:p0;
                fill_n(left[v],64,-1);fill_n(right[v],83,-1);
                bool ok=true,ok2=true;
                for(int j=a[i];j<b[i];j++){
                    if((left[v][x[j]]>=0 && left[v][x[j]]!=y[j])||
                       (right[v][y[j]]>=0 && right[v][y[j]]!=x[j]))ok=false;
                    left[v][x[j]]=y[j];right[v][y[j]]=x[j];
                    for(int l=a[i];l<j;l++)if((x[j]==x[l])!=(y[j]==y[l]))ok2=false;
                }
                if(ok)g.all|=bit(v);
                if(ok2)h.all|=bit(v);
                assert(ok==ok2);
                if(!ok)continue;
                for(int m=0;m<i;m++)if(bank[m]==bank[i])for(int d=0;d<2;d++){
                    int u=2*m+d;
                    if(!(g.all&bit(u)))continue;
                    bool good=true,agree=true;
                    for(int j=a[i];j<b[i] && (good || agree);j++){
                        if((left[u][x[j]]>=0 && left[u][x[j]]!=y[j]) ||
                           (right[u][y[j]]>=0 && right[u][y[j]]!=x[j]))good=false;
                        int *z=d?p1:p0;
                        for(int l=a[m];l<b[m];l++)if((x[j]==z[l])!=(y[j]==y[l])){agree=false;break;}
                    }
                    if(!good)g.reject(v,u);
                    if(!agree)h.reject(v,u);
                }
            }
        }
    }
    void global(){
        for(int i=0;i<k;i++)for(int j=0;j<i;j++)if(bank[i]!=bank[j]){
            bool same=(ranks[i]&ranks[j])!=0;
            assert(same==bool(intersect[i]&bit(j)));
            if(same)for(int p=0;p<2;p++)for(int q=0;q<2;q++){
                g.reject(2*i+p,2*j+q);h.reject(2*i+p,2*j+q);
            }
        }
    }
};
int brute(const Tape &t,int s,const V &y,bool global){
    int offset=t.u.word[s],k=t.u.word[s+y.size()-1]-offset+1;
    int count=1,best=k;
    for(int i=0;i<k;i++)count*=3;
    for(int mask=0;mask<count;mask++){
        int phase[6],cost=0,z=mask;
        for(int i=0;i<k;i++){phase[i]=z%3;cost+=phase[i]==2;z/=3;}
        if(cost>=best)continue;
        bool ok=true;
        for(int j=0;j<int(y.size()) && ok;j++){
            int p=phase[t.u.word[s+j]-offset];
            if(p==2)continue;
            for(int i=0;i<j;i++){
                int q=phase[t.u.word[s+i]-offset];
                if(q==2)continue;
                bool eq=t.edge[s+i]==t.edge[s+j];
                if((eq && t.t[p][s+j]==t.t[q][s+i])!=((eq || global) && y[i]==y[j])){ok=false;break;}
            }
        }
        if(ok)best=cost;
    }
    return best;
}
void tests(){
    mt19937 gen(63903);
    Instance z;
    for(int r=0;r<1000;r++){
        vector<string> words(1+gen()%6);
        for(auto &w:words){w.assign(1+gen()%5,'A');for(auto &u:w)u+=gen()%4;}
        Run run(words);
        Tape t(run,r%4,{1,0,0,0});
        int s=gen()%run.c.size();
        V y(1+gen()%(run.c.size()-s));
        for(auto &x:y)x=gen()%5;
        z.make(t,s,y);
        for(int j=0;j<2;j++){
            if(j)z.global();
            int loss=brute(t,s,y,j);
            assert(z.g.loss(z.k,64,z.h)==loss);
            assert(z.g.loss(z.k,loss,z.h)==loss);
        }
    }
    Run r({"ABA"});Tape t(r,0,{1,0});
    V y={3,4,5};
    assert(t.t[0][0]==t.t[0][2] && t.t[1][0]!=t.t[1][2]);
    z.make(t,0,y);assert(z.g.loss(z.k,64,z.h)==0);
}
int main(int argc,char **argv){
    assert(argc==2);auto start=Clock::now();
    load();tests();auto &book=books[stoi(argv[1])];
    ofstream out("results/work/W639/wordloss"+book.lang+".tsv");
    out<<"lang arm panel local windows minimum runo start words\n";
    Instance z;
    for(int a=0;a<4;a++){
        int best[9][2],r0[9][2],s0[9][2],wc[9][2],count[9]={};
        for(auto &q:best)q[0]=q[1]=65;
        for(int r=0;r<50;r++){
            Run run(book.runs[r]);
            Tape t(run,a,book.vowel);
            for(auto &p:book.plants[a])if(p.r==r){
                V y=p.y;
                for(int bad=0;bad<2;bad++){
                    if(bad){
                        int j=1;while(j<p.n && run.br[p.s+j])j++;
                        assert(j<p.n);y[j]=y[j-1];
                    }
                    z.make(t,p.s,y);
                    assert(z.g.loss(z.k,65,z.h)==bad);
                    z.global();
                    assert(z.g.loss(z.k,65,z.h)==bad);
                }
            }
            for(int i=0;i<9;i++){
                auto &y=panel[i];int n=y.size();
                for(int s=0;s+n<=int(run.c.size());s++){
                    z.make(t,s,y);count[i]++;
                    for(int j=1;j>=0;j--){
                        if(!j)z.global();
                        int v=z.g.loss(z.k,best[i][j],z.h);
                        if(v<best[i][j]){
                            best[i][j]=v;r0[i][j]=r+1;s0[i][j]=s;wc[i][j]=z.k;
                        }
                    }
                }
            }
            if(chrono::duration<double>(Clock::now()-start).count()>1200){
                cerr<<"cap after runo "<<r+1<<" of "<<arms[a]<<"\n";return 2;
            }
        }
        for(int i=0;i<9;i++)for(int j=0;j<2;j++)
            out<<book.lang<<" "<<arms[a]<<" "<<names[i]<<" "<<j<<" "<<count[i]<<" "
               <<best[i][j]<<" "<<r0[i][j]<<" "<<s0[i][j]<<" "<<wc[i][j]<<endl;
        cerr<<book.lang<<arms[a]<<" "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds cumulative\n";
    }
}
