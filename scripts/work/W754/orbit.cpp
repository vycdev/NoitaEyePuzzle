#include "decision.hpp"
#include "cover.hpp"
#include <iostream>
#include <ctime>
#include <string>
#include <set>
#include <sys/resource.h>
using namespace feedback;
using namespace cover;
using U=uint8_t;
using Row=array<U,80>;
using Powers=array<I,80>;
double cpu(){return double(clock())/CLOCKS_PER_SEC;}
Powers powers(I p,I g){
    Powers out;I r=1;
    for(I& x:out){r=r*g%p;x=r;}
    return out;
}
struct Cycle {
    int m=0;
    int event[80];
    template<class T> I sum(const T& v)const{
        I z=0;
        for(int i=0;i<m;i+=2)z+=I(v[event[i]])-v[event[i+1]];
        return z;
    }
    void check(const U* w,int a,int d)const{
        assert(m>=2 && !(m%2));
        int x[30]{},h[31]{};
        for(int i=0;i<m;i++){
            int t=event[i],sign=i%2?-1:1;
            x[w[t]]+=sign;h[t<d?a:w[t-d]]+=sign;
        }
        for(int j=0;j<a;j++)assert(!x[j] && !h[j]);
        assert(h[a]==0);
    }
};
struct Basis {
    Cycle cyc[80];
    int n=0,id[80];Vec a{};
    Basis(const U* w,int alphabet,int d,const Powers& pow,I p,bool replay,int length=80){
        // Build a spanning forest in clock order (reverse on replay).
        // Prefer repeated edges, then short alternating paths.
        int head[V],to[160],next[160],time[160],comp[V],size=0;
        fill_n(head,V,-1);iota(comp,comp+V,0);
        auto arc=[&](int i,int j,int t){
            next[size]=head[i];time[size]=t;to[size]=j;head[i]=size++;
        };
        for(int l=0;l<length;l++){
            int t=replay?length-1-l:l;
            int x=w[t],h=alphabet+(t<d?alphabet:w[t-d]);
            if(comp[x]!=comp[h]){
                int old=comp[x],dest=comp[h];
                for(int j=0;j<=2*alphabet;j++)if(comp[j]==old)comp[j]=dest;
                arc(x,h,t);arc(h,x,t);continue;
            }
            int q[V],pred[V],via[V];
            q[0]=x;pred[x]=-1;int end=1;
            for(int j=0;j<end && q[j]!=h;j++){
                int u=q[j];
                for(int r=head[u];r>=0;r=next[r])if(to[r]!=pred[u]){
                    q[end++]=to[r];pred[to[r]]=u;via[to[r]]=time[r];
                }
            }
            auto& c=cyc[n++];
            c.event[c.m++]=t;
            for(int v=h;v!=x;v=pred[v])c.event[c.m++]=via[v];
        }
        int count=0;
        for(int len=2;len<=80 && count<K;len+=2)for(int j=0;j<n && count<K;j++){
            if(cyc[j].m!=len)continue;
            I r=mod(cyc[j].sum(pow),p);if(!r)continue;
            cyc[j].check(w,alphabet,d);
            a[count]=r;id[count++]=j;
        }
        assert(count==K);
    }
    Box intervals(const Row& y,bool replay,bool floor_mask) const{
        Box box;
        for(int i=0;i<K;i++){
            const Cycle& c=cyc[id[i]];
            int m=c.m,limit=81*m/2;
            if(floor_mask){
                I v=replay?c.sum(y):mod(c.sum(y),82);
                box.lo[i]=2*v-m;box.hi[i]=2*v+m;
            }else if(replay){
                // Enumerate all permitted signed rounded sums. Consecutive
                // values are 82 apart; subtract 81 per step to unwrap.
                I v=c.sum(y);int low=100000,high=-100000;
                for(int j=-m;j<=m;j++){
                    int total=int(v)+82*j;
                    if(abs(total)>limit)continue;
                    int u=total-81*j;
                    low=min(low,2*u-m);high=max(high,2*u+m);
                }
                assert(low<=high);box.lo[i]=low;box.hi[i]=high;
            }else{
                I v=mod(c.sum(y),82);
                box.lo[i]=2*(v+ceil_div(-limit-v,82))-m;
                box.hi[i]=2*(v+floor_div(limit-v,82))+m;
            }
        }
        return box;
    }
};
struct Stats {
    I trials=0,empty=0,total=0,maxbox=0,inside=0,exact=0,passed=0;
    void print(){cout<<" "<<trials<<" "<<empty<<" "<<total<<" "<<maxbox<<" "<<inside<<" "<<exact<<" "<<passed;}
};
struct Case {
    const U *w;int alphabet,d;
    I p,g;
    const Powers& pow;
    bool replay;
    Basis basis;
    Lattice lat;
    Case(const U* v,int a,int lag,I prime,I gen,const Powers& h,bool alt,int length=80):
        w(v),alphabet(a),d(lag),p(prime),g(gen),pow(h),replay(alt),
        basis(v,a,lag,h,prime,alt,length),lat(basis.a,prime,alt){}
    Row residual(const Row& y,I s,bool floor_mask=false)const{
        Row z;I t=s;
        for(int i=0;i<80;i++){
            I r;
            if(replay)r=floor_mask?82*(pow[i]*s%p)/p:(162*(pow[i]*s%p)+p)/(2*p);
            else {t=t*g%p;r=floor_mask?82*t/p:(81*t+p/2)/p;}
            z[i]=(y[i]+82-r)%82;
        }
        return z;
    }
    template<class Pass> void search(const Row& y,Stats& st,Pass accept,bool floor_mask=false,int upto=0)const{
        I denom=floor_mask?164:162;
        st.trials++;
        Box box=basis.intervals(y,replay,floor_mask);
        auto n=lat.project(box,replay,denom);
        I total=1;
        for(int i=0;i<K;i++){
            I width=n.hi[i]-n.lo[i]+1;
            if(width<=0){st.empty++;return;}
            assert(total<=I(1e12)/width);
            total*=width;
        }
        st.total+=total;st.maxbox=max(st.maxbox,total);
        Vec cut{},span{};
        for(int i=0;i<K;i++){
            cut[i]=box.lo[i]*p;span[i]=(box.hi[i]-box.lo[i])*p;
        }
        auto visit=[&](I s){
            if(!replay){
                for(int i=0;i<K;i++){
                    if(mod(denom*(s*basis.a[i]%p)-cut[i],denom*p)>span[i])return;
                }
            }else{
                for(int i=K-1;i>=0;i--){
                    auto& c=basis.cyc[basis.id[i]];
                    I value=0;
                    for(int j=0;j<c.m;j+=2)
                        value+=pow[c.event[j]]*s%p-pow[c.event[j+1]]*s%p;
                    I t=denom*value-cut[i];
                    if(floor_div(t,denom*p)<ceil_div(t-span[i],denom*p))return;
                }
            }
            st.inside++;
            Row z=residual(y,s,floor_mask);
            for(int i=0;i<K;i++)if(basis.cyc[basis.id[i]].sum(z)%82)return;
            st.exact++;
            auto test=replay?linear<82>:graph<82>;
            for(int lag=d;lag<=max(d,upto);lag++)
                if(test(equations(alphabet,Trial{w,z.data(),lag},80))==PASS)accept(s,lag);
        };
        if(replay)lat.odometer(n,visit);else lat.walk(n,0,0,visit);
    }
};
void controls(){
    int n;cin>>n;
    I checks=0,good=0;
    for(int h=0;h<n;h++){
        I p,g,planted;int a,d;
        cin>>p>>g>>planted>>a>>d;
        Row w,y;
        for(auto q:{&w,&y})for(auto& x:*q){int c;cin>>c;assert(cin);x=c;}
        Powers pow=powers(p,g);
        set<I> prev;
        for(int rep=0;rep<2;rep++){
            Case test(w.data(),a,d,p,g,pow,rep);
            Stats st;set<I> found;
            test.search(y,st,[&](I s,int){found.insert(s);});
            if(planted)assert(found.count(planted));
            if(rep)assert(prev==found);
            else prev=found;
        }
        if(p<100000){
            for(I s=1;s<p;s++){
                I t=s;System sys;sys.a=a;
                for(int i=0;i<80;i++){
                    t=t*g%p;
                    int z=(y[i]+82-(81*t+p/2)/p)%82;
                    sys.add(w[i],i<d?a:w[i-d],z);
                }
                bool v=graph<82>(sys)==PASS;
                assert(prev.count(s)==v);
                good+=v;checks++;
            }
        }
    }
    cout<<"controls "<<n<<" "<<checks<<" "<<good<<" "<<cpu()<<endl;
}
#include "wide.hpp"
#ifndef W754_DIRECT
int main(int argc,char** argv){
    rlimit lim{1500,1500};assert(!setrlimit(RLIMIT_CPU,&lim));
    ios::sync_with_stdio(false);cin.tie(nullptr);assert(argc==2);
    if(argv[1][1]=='X')return wide(argv[1][0]);
    if(argv[1][0]=='C'){controls();return 0;}
    bool rep=argv[1][0]=='B';
    Powers v=powers(P0,16807);
    array<Row,8> y;
    for(Row& r:y)for(U& x:r){int b;cin>>b;assert(cin && b>=0 && b<82);x=b;}
    int a,n,k;string lang;
    while(cin>>lang>>a>>n>>k){
        vector<U> text(n);
        for(U& c:text){int x;cin>>x;assert(cin && x>=0 && x<a);c=x;}
        vector<int> off(k);for(int& i:off){cin>>i;assert(cin && i+80<=n);}
        for(int d=1;d<=4;d++){
            Stats stats[8];
            using Hit=pair<I,int>;
            vector<Hit> hits[8];
            for(int j=0;j<k;j++){
                int offset=off[rep?k-1-j:j];
                Case test(text.data()+offset,a,d,P0,16807,v,rep);
                for(int q=0;q<8;q++){
                    test.search(y[q],stats[q],[&](I s,int){hits[q].emplace_back(s,offset);});
                }
                if(j%512==0 && cpu()>1485){cout<<"cap "<<lang<<" "<<d<<" "<<j<<endl;return 2;}
            }
            cout<<lang<<" "<<d;
            for(int q=0;q<8;q++){
                auto& z=hits[q];
                sort(z.begin(),z.end());z.erase(unique(z.begin(),z.end()),z.end());
                stats[q].passed=z.size();stats[q].print();
            }
            for(int q=0;q<8;q+=2){
                int done=0,ok=0;bool cap=false;
                for(auto [s,i]:hits[q]){
                    auto& r=hits[q+1];
                    for(auto it=lower_bound(r.begin(),r.end(),Hit{s,0});it!=r.end() && it->first==s;it++){
                        if(done==2000000){cap=true;break;}
                        Row lz=Case(text.data()+i,a,d,P0,16807,v,rep).residual(y[q],s);
                        Row rz=Case(text.data()+it->second,a,d,P0,16807,v,rep).residual(y[q+1],s);
                        auto check=rep?linear<82>:graph<82>;
                        ok+=check(equations(a,{text.data()+i,lz.data(),d},80,{text.data()+it->second,rz.data(),d}))==PASS;
                        done++;
                    }
                    if(cap)break;
                }
                cout<<" "<<done<<" "<<ok<<" "<<cap;
            }
            cout<<" "<<cpu()<<endl;
        }
    }
}
#endif
