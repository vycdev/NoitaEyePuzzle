// Final follow-up: unknown periodic clock plus an unknown advance per period.
#include "decision.hpp"
#include <iostream>
#include <fstream>
#include <ctime>
#include <string>
#include <sys/resource.h>
using namespace feedback;
using U=uint8_t;
using W=uint64_t;
using Row=array<U,80>;
constexpr int M=94;
struct Word {
    const U *w;int a,d,n;
    W bits[80]; // H(sentinel) absorbed in X
    Word(const U *data,int alphabet,int lag,int len=80):w(data),a(alphabet),d(lag),n(len){
        assert(a<=30 && n<=80);
        for(int i=0;i<n;i++)bits[i]=(W(1)<<w[i])|(i<d?0:W(1)<<(a+w[i-d]));
    }
};
struct Both {
    const Word& x;
    const Word* v=nullptr;
    // A: successive differences, plus first-period equations across
    // panels. State columns occupy at most 60 bits. B: include clock
    // columns explicitly with the drift parity, use opposite pivot order.
    template<bool Direct> W parity(int q,const W* l,const W* r,W live)const{
        using Mask=conditional_t<Direct,Bits,W>;
        Mask basis[M]{};W values[M];
        for(int side=0;side<=(v!=nullptr);side++){
            const Word& y=side?*v:x;
            const W* z=side?r:l;
            for(int t=Direct||side?0:q;t<x.n;t++){
                Mask row=y.bits[t];W b=z[t];
                if constexpr(Direct){
                    row|=Bits(1)<<(2*x.a+1+t%q);
                    if((t/q)&1)row|=Bits(1)<<(2*x.a);
                }else if(t<q){
                    row^=x.bits[t];b^=l[t];
                }else{
                    row^=y.bits[t-q]^(W(1)<<(2*x.a));b^=z[t-q];
                }
                while(row){
                    int j;
                    if constexpr(Direct)
                        j=W(row>>64)?127-__builtin_clzll(W(row>>64)):63-__builtin_clzll(W(row));
                    else j=__builtin_ctzll(row);
                    if(!basis[j]){basis[j]=row;values[j]=b;break;}
                    row^=basis[j];b^=values[j];
                }
                if(!row){
                    live&=~b;
                    if(!live)return 0;
                }
            }
        }
        return live;
    }
    template<int P,bool Direct> bool odd(int q,const U* left,const U* right) const{
        const int width=2*x.a+1+(Direct?q:0);
        int matrix[M][M],line[M];
        bool seen[M]{};
        for(int side=0;side<=(v!=nullptr);side++){
            const Word& y=side?*v:x;
            const U *z=side?right:left;
            for(int t=(Direct||side)?0:q;t<x.n;t++){
                fill_n(line,width,0);
                if constexpr(Direct){
                    // Clock columns first, followed by feedback and X.
                    line[t%q]=1;
                    line[q]=(t/q)%P;
                    if(t>=y.d)line[q+1+y.w[t-y.d]]=1;
                    line[q+1+y.a+y.w[t]]=1;
                    line[width]=z[t]%P;
                }else{
                    const Word& old=t<q?x:y;
                    int j=t<q?t:t-q;
                    line[y.w[t]]=1;
                    if(t>=y.d)line[y.a+y.w[t-y.d]]=1;
                    line[old.w[j]]=(line[old.w[j]]+P-1)%P;
                    if(j>=old.d){
                        int k=old.a+old.w[j-old.d];
                        line[k]=(line[k]+P-1)%P;
                    }
                    line[2*x.a]=t>=q;
                    line[width]=(z[t]+P-(t<q?left[t]:z[j])%P)%P;
                }
                int j=0;
                for(;j<width;j++)if(line[j]){
                    if(!seen[j]){
                        seen[j]=true;
                        int mult=1;
                        if constexpr(!Direct)while(line[j]*mult%P!=1)++mult;
                        for(int k=j;k<=width;k++)matrix[j][k]=line[k]*mult%P;
                        break;
                    }
                    int factor=P-line[j],scale=Direct?matrix[j][j]:1;
                    for(int k=j+1;k<=width;k++)
                        line[k]=(scale*line[k]+factor*matrix[j][k])%P;
                }
                if(j==width && line[j])return false;
            }
        }
        return true;
    }
};
double elapsed(){return double(clock())/CLOCKS_PER_SEC;}
void tiny(){
    long tested=0,passed=0;
    for(int id=0;id<64;id++)for(int d:{1,2}){
        U u[6];for(int i=0;i<6;i++)u[i]=(id>>i)&1;
        Word x(u,2,d,3),v(u+3,2,d,3);Both pair{x,&v};
        bool have[46656]{};
        // Gauge C[0] and H[*] zero. Exhaust X0,X1,H0,H1,C1,drift.
        for(int i=0;i<46656;i++){
            int b=i,m[6];for(int& a:m){a=b%6;b/=6;}
            int y=0;
            for(int j=5;j>=0;j--){
                int t=j%3;
                int z=m[u[j]]+(t>=d?m[2+u[j-d]]:0)+(t%2)*m[4]+(t/2)*m[5];
                y=6*y+z%6;
            }
            have[y]=true;
        }
        for(int i=0;i<46656;i++){
            U z[6];W bits[6];
            int b=i;for(int j=0;j<6;j++){z[j]=b%6;bits[j]=z[j]&1;b/=6;}
            bool a=pair.parity<false>(2,bits,bits+3,1),c=pair.parity<true>(2,bits,bits+3,1);
            assert(a==c);
            if(a)assert((pair.odd<3,false>(2,z,z+3)==have[i] && pair.odd<3,true>(2,z,z+3)==have[i]));
            else assert(!have[i]);
            tested++;passed+=have[i];
        }
    }
    cout<<"tiny "<<tested<<" "<<passed<<endl;
}
void controls(){
    tiny();
    int k;cin>>k;
    for(int j=0;j<k;j++){
        int a,d,q,b2,b41;cin>>a>>d>>q>>b2>>b41;
        Row u,v,x,y;
        for(auto p:{&u,&v,&x,&y})for(auto& i:*p){int c;cin>>c;assert(cin);i=c;}
        Word one(u.data(),a,d),two(v.data(),a,d);
        W b[80],c[80];
        for(int t=0;t<80;t++){b[t]=x[t]&1;c[t]=y[t]&1;}
        for(int side=0;side<3;side++){
            Both pair{side==2?two:one,side==0?&two:nullptr};
            auto l=side==2?y.data():x.data();auto r=y.data();auto left=side==2?c:b;
            assert(pair.parity<true>(q,left,c,1)==bool(side||b2));
            assert(pair.parity<false>(q,left,c,1)==bool(side||b2));
            assert((pair.odd<41,true>(q,l,r)==bool(side||b41)));
            assert((pair.odd<41,false>(q,l,r)==bool(side||b41)));
        }
    }
    cout<<"plants "<<k<<" "<<elapsed()<<endl;
}
struct Record {
    W count[2]{},pass[2]{},joins=0,eq=0,both=0;
    vector<int> keep[2];
};
struct Period {
    string lang;
    int a,d;
    vector<int> offsets;
    vector<U> text;
    W rhs[80]{};
    vector<Row> z;
    Record stats[33][22];
    template<bool Replay> bool scan(ofstream& out){
        for(int i=0;i<int(offsets.size());i++){
            Word x(text.data()+offsets[i],a,d);
            Both y{x};
            for(int q=17;q<=32;q++){
                W candidates=y.parity<Replay>(q,rhs,nullptr,(W(1)<<44)-1),pass=0;
                for(W b=candidates;b;b&=b-1){
                    int j=__builtin_ctzll(b);
                    auto& r=stats[q][j/2];
                    ++r.count[j%2];
                    if(y.odd<41,Replay>(q,z[j].data(),nullptr)){
                        ++r.pass[j%2];r.keep[j%2].push_back(i);
                        pass|=W(1)<<j;
                    }
                }
                if(candidates){
                    int id=i*100+q;
                    out.write((char*)&id,sizeof id);out.write((char*)&candidates,sizeof candidates);
                    out.write((char*)&pass,sizeof pass);
                }
            }
            if(i%1024==0 && elapsed()>1485)return false;
        }
        for(int q=17;q<=32;q++)for(int j=0;j<22;j++){
            auto& r=stats[q][j];
            for(int i:r.keep[0]){
                Word x(text.data()+offsets[i],a,d);
                for(int l:r.keep[1]){
                    if(r.joins==2000000)break;
                    Word v(text.data()+offsets[l],a,d);
                    Both y{x,&v};W bit=W(1)<<(2*j),rhs2[80];
                    for(int t=0;t<80;t++)rhs2[t]=rhs[t]>>1;
                    ++r.joins;
                    int result=0;
                    if(y.parity<Replay>(q,rhs,rhs2,bit)){
                        r.eq++;result=1;
                        if(y.odd<41,Replay>(q,z[2*j].data(),z[2*j+1].data())){r.both++;result++;}
                    }
                    out.put(result);
                    if(r.joins%8192==0 && elapsed()>1485)return false;
                }
                if(r.joins==2000000)break;
            }
            cout<<lang<<" "<<d<<" "<<q<<" "<<j<<" "<<r.count[0]<<" "<<r.count[1]<<" "
                <<r.pass[0]<<" "<<r.pass[1]<<" "<<r.joins<<" "<<r.eq<<" "<<r.both<<"\n";
        }
        cout<<"end "<<lang<<" "<<d<<" "<<elapsed()<<endl;
        return true;
    }
};
int main(int argc,char** argv){
    rlimit lim{1500,1500};assert(!setrlimit(RLIMIT_CPU,&lim));
    ios::sync_with_stdio(false);cin.tie(nullptr);assert(argc>=2);
    if(argv[1][0]=='C'){controls();return 0;}
    assert(argc==3);
    ofstream out(argv[2],ios::binary);
    Period o;
    o.z.resize(44);
    for(int j=0;j<44;j++)for(int t=0;t<80;t++){
        int w;cin>>w;assert(cin && w>=0 && w<82);o.z[j][t]=w;o.rhs[t]|=W(w&1)<<j;
    }
    int n,m;
    while(cin>>o.lang>>o.a>>n>>m){
        o.text.resize(n);o.offsets.resize(m);
        for(auto& c:o.text){int u;cin>>u;assert(cin && u>=0 && u<o.a);c=u;}
        for(auto& v:o.offsets){cin>>v;assert(cin && v>=0 && v+80<=n);}
        for(o.d=1;o.d<=4;o.d++){
            for(auto& group:o.stats)for(auto& r:group)r=Record{};
            if(!(argv[1][0]=='A'?o.scan<false>(out):o.scan<true>(out)))return 2;
            assert(out.good());
        }
    }
}
