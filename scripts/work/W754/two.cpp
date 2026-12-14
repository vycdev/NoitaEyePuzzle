// Follow-up 4: membership in the sum of letter-indicator spaces and
// two independently delayed copies, with sentinel values absorbed in X.
#include "decision.hpp"
#include <iostream>
#include <fstream>
#include <string>
#include <ctime>
#include <map>
#include <sys/resource.h>
using namespace feedback;
using U=uint8_t;
using W=uint64_t;
using Row=array<U,80>;
constexpr int M=90;
int pop(W x){return __builtin_popcountll(x);}
int low(Bits b){return W(b)?__builtin_ctzll(b):64+__builtin_ctzll(W(b>>64));}
int high(Bits b){return W(b>>64)?127-__builtin_clzll(W(b>>64)):63-__builtin_clzll(W(b));}
struct Word {
    const U* w;
    int a,n;
    Bits col[30]{},base[80];
    Word(const U *p,int alphabet,int len=80):w(p),a(alphabet),n(len){
        assert(a<=30 && n<=80);
        for(int i=0;i<n;i++){
            base[i]=Bits(1)<<w[i];
            col[w[i]]|=Bits(1)<<i;
        }
    }
};
// If a new term starts at t, only candidates consistent through t-1 need
// checking. 'until' records first contradiction or n. It can prune an
// entire suffix of the delay menu without assuming monotonicity within it.
struct TestBits {
    W pass;
    int until;
};
TestBits row_test(const Word& x,int d,int e,const W *rhs,W mask){
    Bits piv[M]{};W val[M];
    for(int t=0;t<x.n;t++){
        Bits r=x.base[t];W b=rhs[t];
        if(t>=d)r|=x.base[t-d]<<x.a;
        if(t>=e)r|=x.base[t-e]<<(2*x.a);
        while(r){
            int k=high(r);
            if(!piv[k]){piv[k]=r;val[k]=b;break;}
            r^=piv[k];b^=val[k];
        }
        if(!r){
            mask&=~b;
            if(!mask)return {0,t};
        }
    }
    return {mask,x.n};
}
TestBits column_test(const Word& x,int d,int e,const W *rhs,W mask){
    Bits space[80]{};
    const Bits clip=(Bits(1)<<x.n)-1;
    for(int offset:{e,d,0}) if(offset<x.n){
        for(int i=x.a-1;i>=0;i--){
            Bits c=(x.col[i]<<offset)&clip;
            while(c){
                int j=low(c);
                if(!space[j]){space[j]=c;break;}
                c^=space[j];
            }
        }
    }
    W y[80];copy_n(rhs,x.n,y);
    for(int t=0;t<x.n;t++){
        if(!space[t]){
            mask&=~y[t];if(!mask)return {0,t};
        }else if(y[t]){
            for(Bits b=space[t]&(space[t]-1);b;b&=b-1)y[low(b)]^=y[t];
        }
    }
    return {mask,x.n};
}
// General equation system for one or two sides. Forward insertion with
// explicit normalization, versus column space with division-free pivots.
struct Matrix {
    int a,n,d,e;
    const U *u,*v,*z,*r;
    int height() const{return v?2*n:n;}
    int width() const{return a*(1+(d<n)+(e<n));}
    template<int P> bool rows()const{
        int m=width();
        bool used[M]{};
        int piv[M][M+1],w[M+1];
        for(int i=0;i<height();i++){
            int t=i%n;
            const U *letters=i<n?u:v;
            fill_n(w,m,0);
            w[letters[t]]=1;
            if(t>=d)w[a+letters[t-d]]=1;
            if(t>=e)w[2*a+letters[t-e]]=1;
            w[m]=(i<n?z:r)[t]%P;
            int k=0;
            for(;k<m;k++)if(w[k]){
                int f=w[k];
                if(!used[k]){
                    int inv=1;while(inv*f%P!=1)++inv;
                    for(int j=k;j<=m;j++)piv[k][j]=w[j]*inv%P;
                    used[k]=true;break;
                }
                for(int j=k;j<=m;j++)w[j]=(w[j]+(P-f)*piv[k][j])%P;
            }
            if(k==m && w[m])return false;
        }
        return true;
    }
    template<int P> bool columns()const{
        int h=height();
        bool seen[160]{};
        int cols[160][160],c[160];
        for(int j=width()-1;j>=-1;j--){
            int off=j<0?0:(j<a?0:j<2*a?d:e);
            for(int i=0;i<h;i++){
                int t=i%n;
                if(j<0)c[i]=(i<n?z:r)[t]%P;
                else c[i]=t>=off && (i<n?u:v)[t-off]==j%a;
            }
            for(int i=h-1;i>=0;i--)if(c[i]){
                if(!seen[i]){
                    if(j<0)return false;
                    seen[i]=true;copy_n(c,i+1,cols[i]);break;
                }
                int u0=cols[i][i],v0=P-c[i];
                for(int k=0;k<=i;k++)c[k]=(c[k]*u0+cols[i][k]*v0)%P;
            }
        }
        return true;
    }
};
void tiny(){
    long count=0,passed=0;
    for(int x=0;x<16;x++)for(int d=1;d<4;d++)for(int e=d+1;e<=4;e++){
        Row w{},z{};
        for(int i=0;i<4;i++)w[i]=x>>i&1;
        Word word(w.data(),2,4);
        bool table[1296]{};
        for(int k=0;k<46656;k++){
            int f[6],p=k;for(int& c:f){c=p%6;p/=6;}
            int y=0;
            for(int i=3;i>=0;i--){
                int t=f[w[i]];
                if(i>=d)t+=f[2+w[i-d]];
                if(i>=e)t+=f[4+w[i-e]];
                y=y*6+t%6;
            }
            table[y]=true;
        }
        for(int y=0;y<1296;y++){
            W rhs[4];int p=y;
            for(int i=0;i<4;i++){z[i]=p%6;rhs[i]=z[i]&1;p/=6;}
            Matrix eq{2,4,d,e,w.data(),nullptr,z.data(),nullptr};
            auto l=row_test(word,d,e,rhs,1),r=column_test(word,d,e,rhs,1);
            assert(l.pass==r.pass && l.until==r.until && l.pass==eq.rows<2>() && l.pass==eq.columns<2>());
            bool ok=eq.rows<3>();
            assert(ok==eq.columns<3>() && table[y]==(ok && l.pass));
            count++;passed+=table[y];
        }
    }
    cout<<"tiny "<<count<<" "<<passed<<endl;
}
void controls(){
    tiny();
    int n;cin>>n;
    for(int i=0;i<n;i++){
        int a,d,e,b2,b41;cin>>a>>d>>e>>b2>>b41;
        Row u,v,z,r;
        for(auto p:{&u,&v,&z,&r})for(U& j:*p){int c;cin>>c;assert(cin);j=c;}
        for(bool reverse:{false,true}){
            if(reverse){swap(u,v);swap(z,r);}
            Word w(u.data(),a);
            W parity[80];for(int t=0;t<80;t++)parity[t]=z[t]&1;
            Matrix single{a,80,d,e,u.data(),nullptr,z.data(),nullptr};
            assert(row_test(w,d,e,parity,1).pass && column_test(w,d,e,parity,1).pass);
            assert(single.rows<41>() && single.columns<41>());
            Matrix pair{a,80,d,e,u.data(),v.data(),z.data(),r.data()};
            assert(pair.rows<2>()==b2 && pair.columns<2>()==b2);
            assert(pair.rows<41>()==b41 && pair.columns<41>()==b41);
        }
    }
    cout<<"plants "<<n<<endl;
}
double seconds(){return double(clock())/CLOCKS_PER_SEC;}
struct Stat{
    W trials=0,solves=0,parity=0,both=0;
};
int main(int argc,char** argv){
    rlimit lim{1500,1500};assert(!setrlimit(RLIMIT_CPU,&lim));
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc>=2);
    if(argv[1][0]=='C'){controls();return 0;}
    assert(argc==3);
    ofstream output(argv[2],ios::binary);
    bool second=argv[1][0]=='B';
    auto test=second?column_test:row_test;
    int m;cin>>m;
    assert(m<=62 && m%2==0);
    vector<Row> z(m);
    W rhs[80]{};
    for(int j=0;j<m;j++)for(int i=0;i<80;i++){
        int c;cin>>c;assert(cin && c>=0 && c<82);
        z[j][i]=c;rhs[i]|=W(c&1)<<j;
    }
    string lang;int a,n,num;
    while(cin>>lang>>a>>n>>num){
        vector<U> text(n);
        for(U& v:text){int k;cin>>k;assert(k>=0 && k<a);v=k;}
        vector<int> off(num);
        for(int& i:off){cin>>i;assert(cin && i+80<=n);}
        Stat stats[3];
        map<array<int,3>,array<vector<int>,2>> keep;
        W hash=0,jobs=0;
        for(int index=0;index<num;index++){
            Word x(text.data()+off[index],a);
            auto attempt=[&](int d,int e){
                auto r=test(x,d,e,rhs,(W(1)<<m)-1);
                int taps=(d<80)+(e<80);
                auto& s=stats[taps];s.solves+=m;s.parity+=pop(r.pass);
                W full=0;
                for(W b=r.pass;b;b&=b-1){
                    int j=__builtin_ctzll(b);
                    Matrix eq{a,80,d,e,x.w,nullptr,z[j].data(),nullptr};
                    if(second?eq.columns<41>():eq.rows<41>()){
                        full|=W(1)<<j; s.both++;
                        keep[{d,e,j/2}][j%2].push_back(index);
                    }
                }
                // Compare exact outcomes on every parity survivor.
                if(r.pass){
                    int id=index*10000+d*100+e;
                    output.write((char*)&id,sizeof id);
                    output.write((char*)&r.pass,sizeof r.pass);
                    output.write((char*)&full,sizeof full);
                }
                hash=hash*1000003+(r.until*10000+d*100+e);
                return r.until;
            };
            int t0=attempt(80,80);
            for(int d=1;d<80 && d<=t0;d++){
                int t1=attempt(d,80);
                for(int e=d+1;e<80 && e<=t1;e++)attempt(d,e);
            }
            if(index%1024==0 && seconds()>1485){cout<<"cap "<<lang<<" "<<index<<endl;return 2;}
        }
        stats[0].trials=W(num)*m;stats[1].trials=stats[0].trials*79;stats[2].trials=stats[0].trials*3081;
        for(int i=0;i<3;i++){
            auto s=stats[i];
            cout<<lang<<" "<<i<<" "<<s.trials<<" "<<s.solves<<" "<<s.parity<<" "<<s.both<<endl;
        }
        W passed=0,cap=0;
        for(auto& item:keep){
            auto [d,e,j]=item.first;
            auto& sides=item.second;
            int count=0;
            for(int l:sides[0]){
                for(int r:sides[1]){
                    if(count>=2000000)break;
                    Matrix eq{a,80,d,e,text.data()+off[l],text.data()+off[r],z[2*j].data(),z[2*j+1].data()};
                    bool good=second?(eq.columns<2>() && eq.columns<41>()):(eq.rows<2>() && eq.rows<41>());
                    output.put(good);jobs++;passed+=good;count++;
                    if(count%8192==0 && seconds()>1485)return 2;
                }
                if(count>=2000000)break;
            }
            cap+=sides[0].size()*sides[1].size()>W(count);
        }
        assert(output.good());
        cout<<"end "<<lang<<" "<<jobs<<" "<<passed<<" "<<cap<<" "<<hash<<" "<<seconds()<<endl;
    }
}
