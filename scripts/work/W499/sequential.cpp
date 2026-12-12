// Count legal extensions of an injection. Only the difference of offset
// increments matters for each pair of positions, even at nonadjacent repeats.
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <random>
#include <vector>
#include <cmath>
using namespace std;

using Mask=__uint128_t;
Mask bit(int n) {return Mask(1)<<n;}
int size_of(Mask x) {return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
mt19937_64 gen;
int pick(uint64_t n) {
    uint64_t x;
    do { x=gen(); } while(x < (-n)%n);
    return x%n;
}

struct Schedule {
    int w,m,u[26],v[26];
    int du[26][26],dv[26][26];
    bool conflict[26][26];
    Schedule(int width,int modulus,int p,int q):w(width),m(modulus) {
        const int gear[]={7,6,7,5,6,7,6,8,6,10,5,6,5,7,6,5,9};
        u[0]=v[0]=0;
        for(int i=1;i<w;i++){
            u[i]=(u[i-1]+gear[(p+i-1)%17])%m;
            v[i]=(v[i-1]+gear[(q+i-1)%17])%m;
        }
        for(int i=0;i<w;i++) for(int j=0;j<w;j++) {
            du[i][j]=(u[j]+m-u[i])%m;
            dv[i][j]=(v[j]+m-v[i])%m;
            conflict[i][j]=du[i][j]!=dv[i][j] || abs(i-j)==1;
        }
    }
};

struct Source {
    int d=0,cls[26],head[26],prev[26];
    Source(const int *text,int w) {
        int table[83]={};
        for(int i=0;i<w;i++) {
            int c=text[i];
            if(!table[c]) {
                head[d]=-1;
                table[c]=++d;
            }
            int a=cls[i]=table[c]-1;
            prev[i]=head[a];
            head[a]=i;
        }
    }
    Mask banned(int a,const Schedule &g,const int *rank,Mask used) const {
        Mask bad=used;
        for(int i=head[a];i>=0;i=prev[i]) {
            for(int j=0;j<g.w;j++) {
                int b=cls[j];
                if(b>a || !g.conflict[i][j]) continue;
                if(b==a) {
                    if(!g.du[i][j] || !g.dv[i][j]) return bit(g.m)-1;
                } else {
                    int x=rank[b]+g.du[i][j], y=rank[b]+g.dv[i][j];
                    bad|=bit(x>=g.m?x-g.m:x)|bit(y>=g.m?y-g.m:y);
                }
            }
        }
        return bad;
    }
    // Independent check, encrypting the partial source for each possible rank.
    Mask literal(int a,const Schedule &g,int *rank,Mask used) const {
        Mask bad=used;
        for(int z=0;z<g.m;z++) if(!(used&bit(z))) {
            rank[a]=z;
            int x[26],y[26];
            for(int i=0;i<g.w;i++) if(cls[i]<=a) {
                x[i]=(g.u[i]+rank[cls[i]])%g.m;
                y[i]=(g.v[i]+rank[cls[i]])%g.m;
                for(int j=0;j<i;j++) if(cls[j]<=a) {
                    bool p=x[i]==x[j],q=y[i]==y[j];
                    if(p!=q || (i==j+1 && (p||q))) bad|=bit(z);
                }
            }
        }
        return bad;
    }
    double weight(const Schedule &g,bool audit) const {
        Mask used=0;
        double w=1;
        int rank[26];
        for(int a=0;a<d;a++) {
            Mask b=banned(a,g,rank,used);
            if(audit) assert(literal(a,g,rank,used)==b);
            int k=g.m-size_of(b);
            if(!k) return 0;
            w*=double(k)/(g.m-a);
            int x;
            do { x=pick(g.m); } while(b&bit(x));
            rank[a]=x;
            used|=bit(x);
        }
        return w;
    }
    int eligible(const Schedule &g) const {
        int r[26];
        Mask used=0;
        for(int a=0;a<d;a++) {
            int x;
            do {x=pick(g.m);} while(used&bit(x));
            used|=bit(x);
            r[a]=x;
        }
        for(int i=1;i<g.w;i++) {
            int diff=(r[cls[i]]-r[cls[i-1]]+g.m)%g.m;
            if(diff==g.du[i][i-1] || diff==g.dv[i][i-1]) return 0;
        }
        return 1;
    }
};

struct Test {
    long long leaves=0,hits=0;
    double average=0;
    int rank[26];
    void walk(const Source &s,const Schedule &g,int a,Mask used,double path,double w) {
        if(a==s.d) {
            leaves++;
            int last=rank[a-1];
            hits+=!(s.literal(a-1,g,rank,used^bit(last))&bit(last));
            average+=path*w;
            return;
        }
        Mask b=s.banned(a,g,rank,used);
        int k=g.m-size_of(b);
        for(int z=0;z<g.m;z++) if(!(used&bit(z))) {
            rank[a]=z;
            walk(s,g,a+1,used|bit(z),b&bit(z)?0:path/k,w*k/(g.m-a));
        }
    }
};

int main(int argc,char **argv) {
    assert(argc==5);
    int toys=0,leaves=0,hits=0;
    for(int m:{5,7,9}) for(int p=0;p<4;p++) for(int q=p+1;q<5;q++) {
        Schedule g(5,m,p,q);
        for(int idx=0;idx<243;idx++) {
            int z=idx, text[5];
            for(int &v:text) {v=z%3; z/=3;}
            Source s(text,5);
            Test t;
            t.walk(s,g,0,0,1,1);
            assert(abs(t.average-double(t.hits)/t.leaves)<1e-12);
            toys++; leaves+=t.leaves; hits+=t.hits;
        }
    }
    assert(hits>0 && hits<leaves);
    ifstream input(argv[1]);
    vector<int> text;
    int x;
    while(input>>x) text.push_back(x);
    assert(text.size()>24);
    Schedule g(24,83,stoi(argv[2]),stoi(argv[3]));
    gen.seed(stoull(argv[4]));
    long double sum=0,square=0;
    int valid=0,n=1<<21;
    for(int i=0;i<n;++i) {
        Source s(text.data()+pick(text.size()-23),24);
        assert(s.d<=20);
        double w=s.weight(g,i<128);
        int d=s.eligible(g);
        sum+=w;
        square+=(w-.01*d)*(w-.01*d);
        valid+=d;
    }
    cout<<setprecision(18)<<toys<<' '<<leaves<<' '<<hits<<' '<<n<<' '
        <<sum<<' '<<square<<' '<<valid<<'\n';
}
