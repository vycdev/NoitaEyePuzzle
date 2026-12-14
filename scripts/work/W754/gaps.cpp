#include "decision.hpp"
#include <iostream>
#include <string>
#include <ctime>
#include <sys/resource.h>
using namespace feedback;
using U=uint8_t;
using Text=vector<U>;
using Row=array<U,80>;
using Count=uint64_t;
struct Book {
    int a,n;
    Text text;
    vector<int> offsets;
    void read(){
        int k;cin>>a>>n>>k;
        text.resize(n);offsets.resize(k);
        for(auto& c:text){int v;cin>>v;assert(cin && v>=0 && v<a);c=v;}
        for(int& i:offsets){cin>>i;assert(cin && i>=0 && i<n);}
        for(int i=1;i<n;i++)assert(text[i-1]!=a-1 || text[i]!=a-1);
        for(int i:offsets)assert(text[i]!=a-1);
    }
    // Count choices that stop exactly on the L-th emission. No choice
    // after that point can distinguish another path.
    Bits paths(int L,bool replay) const{
        Bits total=0;
        if(!replay){
            vector<Bits> prev(n+1,1),now(n+1);
            for(int j=1;j<=L;j++){
                now[n]=0;
                for(int i=n-1;i>=0;i--)
                    now[i]=prev[i+1]+(text[i]==a-1?now[i+1]:0);
                prev.swap(now);
            }
            for(int i:offsets)total+=prev[i];
        }else{
            Bits bin[81][81]{};
            for(int i=0;i<=80;i++){
                bin[i][0]=bin[i][i]=1;
                for(int j=1;j<i;j++)bin[i][j]=bin[i-1][j-1]+bin[i-1][j];
            }
            for(int pos:offsets){
                int fixed=0,gaps=0;
                for(int t=pos;t<n && fixed<L;t++){
                    if(t-pos+1>=L) total+=bin[gaps][L-1-fixed];
                    if(text[t]==a-1)gaps++;else fixed++;
                }
            }
        }
        return total;
    }
};
string decimal(Bits n){
    if(n==0)return "0";
    string s;
    while(n){s+=char('0'+n%10);n/=10;}
    reverse(s.begin(),s.end());
    return s;
}
struct Connect {
    int up[V],sz[V],w[V];
    Connect(){for(int i=0;i<V;i++){up[i]=i;sz[i]=1;w[i]=0;}}
    int push(int x,int h,int z,int a){
        int i=x,j=a+h;
        while(i!=up[i]){z-=w[i];i=up[i];}
        while(j!=up[j]){z+=w[j];j=up[j];}
        if(i==j)return z%82?-1:V;
        if(sz[i]>sz[j]){swap(i,j);z=-z;}
        up[i]=j;w[i]=z%82;sz[j]+=sz[i];
        return i;
    }
    void pop(int id){
        if(id==V)return;
        sz[up[id]]-=sz[id];up[id]=id;
    }
};
struct Pivot {
    int col[V],r2[V],r41[V];
    Pivot(){fill_n(col,V,-1);}
    int push(int x,int h,int z,int a){
        int i=x+a+1,j=h,m=z&1,r=z%41;
        while(i!=j){
            if(j<i){swap(i,j);r=-r;}
            if(col[i]<0){
                col[i]=j;r2[i]=m;r41[i]=r%41;return i;
            }
            m^=r2[i];r-=r41[i];i=col[i];
        }
        return m || r%41?-1:V;
    }
    void pop(int id){if(id!=V)col[id]=-1;}
};
struct Result {
    Count attempts=0,passed=0,full=0,hash=0;
    int longest=0;
    vector<Row> hits;
};
template<bool Replay> struct Search{
    const Book& b;
    const Row& z;
    int d,length;
    conditional_t<Replay,Pivot,Connect> sys;
    Row w{};
    Result& out;
    Search(const Book& book,const Row& target,int lag,int len,Result& stats):
        b(book),z(target),d(lag),length(len),out(stats){}
    void emit(int i,int t){
        ++out.attempts;
        w[t]=b.text[i];
        int id=sys.push(w[t],t<d?b.a:w[t-d],z[t],b.a);
        if(id==-1)return;
        out.passed++;
        out.longest=max(out.longest,t+1);
        if(t+1==length){
            ++out.full;
            const auto eq=equations(b.a,{w.data(),z.data(),d},length);
            auto ans=Replay?linear<82>(eq):graph<82>(eq);
            assert(ans!=CYCLE);
            if(ans==PASS)out.hits.push_back(w);
        }else if constexpr(Replay){
            // A skipped space can never be followed by a second gap.
            if(i+1<b.n){
                if(b.text[i+1]==b.a-1 && i+2<b.n)emit(i+2,t+1);
                emit(i+1,t+1);
            }
        }else visit(i+1,t+1);
        sys.pop(id);
    }
    void visit(int i,int t){
        if(i>=b.n)return;
        emit(i,t);
        if(b.text[i]==b.a-1)visit(i+1,t);
    }
    void run(){
        for(int pos:b.offsets){
            Count was=out.passed,tries=out.attempts;
            if constexpr(Replay)emit(pos,0);else visit(pos,0);
            out.hash=out.hash*1000003+(out.passed-was)*10007+(out.attempts-tries);
        }
        sort(out.hits.begin(),out.hits.end());
    }
};
Row readrow(){
    Row r;
    for(U& v:r){int b;cin>>b;assert(cin && b>=0 && b<82);v=b;}
    return r;
}
double seconds(){return double(clock())/CLOCKS_PER_SEC;}
void controls(){
    int k;cin>>k;
    for(int q=0;q<k;q++){
        Book b;b.read();
        int n,d;cin>>n>>d;
        Row z=readrow();
        Result u,v;
        Search<false>(b,z,d,n,u).run();
        Search<true>(b,z,d,n,v).run();
        assert(u.hits==v.hits && u.hash==v.hash && u.full==v.full);
        assert(b.paths(n,false)==b.paths(n,true));
        cout<<q<<" "<<decimal(b.paths(n,false))<<" "<<u.full<<" "<<u.hits.size()<<" "<<u.longest<<"\n";
    }
    cout<<"end "<<seconds()<<endl;
}
int main(int argc,char** argv){
    rlimit lim{1500,1500};assert(!setrlimit(RLIMIT_CPU,&lim));
    ios::sync_with_stdio(false);cin.tie(nullptr);assert(argc==2);
    if(argv[1][0]=='C'){controls();return 0;}
    bool rep=argv[1][0]=='B';
    Book books[2];for(auto& b:books)b.read();
    for(auto& b:books)cout<<"paths "<<decimal(b.paths(80,rep))<<endl;
    int i,d;string name;
    while(cin>>name>>i>>d){
        auto& b=books[i];
        Result sides[2];
        Row z[2]={readrow(),readrow()};
        cout<<name;
        for(int p=0;p<2;p++){
            auto& a=sides[p];
            if(rep)Search<true>(b,z[p],d,80,a).run();
            else Search<false>(b,z[p],d,80,a).run();
            cout<<" "<<a.attempts<<" "<<a.passed<<" "<<a.longest<<" "<<a.full<<" "<<a.hits.size()<<" "<<a.hash;
        }
        int count=0,both=0;
        auto test=rep?linear<82>:graph<82>;
        for(auto& u:sides[0].hits){
            for(auto& v:sides[1].hits){
                if(count>=2000000)break;
                count++;
                both+=test(equations(b.a,{u.data(),z[0].data(),d},80,{v.data(),z[1].data(),d}))==PASS;
            }
            if(count>=2000000)break;
        }
        cout<<" "<<count<<" "<<both<<" "<<seconds()<<endl;
        if(seconds()>1485)return 2;
    }
}
