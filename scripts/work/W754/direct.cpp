// Final audit. The original code locates cases and supplies cycles only.
// No interval arithmetic is used by the direct state counter.
#define W754_DIRECT
#include "orbit.cpp"
#undef W754_DIRECT
#include <tuple>

namespace direct {
constexpr I P=2147483647;
struct Check {
    Row w,y;
    int a,d,last;
    bool floor_mask;
    Powers mult;
    vector<vector<int>> cycles;
    Check(const U *text,Row target,int alphabet,int from,int end,bool use_floor):
        y(target),a(alphabet),d(from),last(end),floor_mask(use_floor){
        copy_n(text,80,w.begin());
        I v=1;
        for(auto& c:mult){v=v*16807%P;c=v;}
    }
    void add(vector<int> t) {
        // Cancellation must remain valid through the whole represented tail.
        assert(t.size()>=2 && !(t.size()&1));
        for(int lag=d;lag<=last;lag++){
            array<int,30> x{};array<int,31> h{};
            int sign=1;
            for(int j:t){
                assert(j>=0 && j<80);
                x[w[j]]+=sign; h[j>=lag?w[j-lag]:a]+=sign;
                sign=-sign;
            }
            for(int k:x)assert(k==0);
            for(int k:h)assert(k==0);
        }
        cycles.push_back(t);
    }
    template<bool Floor> static inline int digit(I value){
        if constexpr(Floor)return (value*82)/P;
        I u=value*81;
        return u/P+(2*(u%P)>P);
    }
    template<bool Floor> int residual(I s,int t)const{
        return int(y[t])-digit<Floor>(s*mult[t]%P);
    }
    // A separate consistency check: alternating propagation across rows.
    bool consistent(const Row& z,int lag)const{
        int x[30],h[31];fill_n(x,a,-1);fill_n(h,a+1,-1);
        for(int p:w)if(x[p]<0){
            x[p]=0;
            bool changed=true;
            while(changed){
                changed=false;
                for(int t=0;t<80;t++){
                    int& j=x[w[t]];int& k=h[t>=lag?w[t-lag]:a];
                    if(j>=0 && k>=0){
                        if((j+k)%82!=z[t])return false;
                    }else if(j>=0){k=(z[t]+82-j)%82;changed=true;}
                    else if(k>=0){j=(z[t]+82-k)%82;changed=true;}
                }
            }
        }
        return true;
    }
    template<bool Floor> void count(I expected,I plant=0)const{
        assert(Floor==floor_mask && !cycles.empty());
        auto& first=cycles.front();
        assert(first.size()==2);
        int i=first[0],j=first[1];
        I step=mult[i],other=mult[j],u=0,v=0;
        int target=y[i]-y[j];
        I hit=0,exact=0,legal=0;
        bool positive=false;
        for(I s=1;s<P;s++){
            // Two running sums with a single subtraction per step.
            u+=step; if(u>=P)u-=P;
            v+=other;if(v>=P)v-=P;
            int diff=digit<Floor>(u)-digit<Floor>(v)-target;
            if(diff!=0 && diff!=-82 && diff!=82)continue;
            hit++;
            bool ok=true;
            for(size_t k=1;k<cycles.size() && ok;k++){
                int sum=0;
                for(int t:cycles[k])sum=residual<Floor>(s,t)-sum;
                ok=sum%82==0;
            }
            if(!ok)continue;
            exact++;
            Row z;
            for(int t=0;t<80;t++)z[t]=(residual<Floor>(s,t)+82)%82;
            for(int lag=d;lag<=last;lag++)if(consistent(z,lag)){
                legal++;if(plant==s)positive=true;
            }
        }
        assert(u==P-step && v==P-other);
        assert(expected<0 || exact==expected);
        if(plant)assert(positive);else assert(!legal);
        cout<<" "<<hit<<" "<<exact<<" "<<legal<<" "<<cpu()<<endl;
    }
    void run(I expected,I plant=0) const {
        if(floor_mask)count<true>(expected,plant);else count<false>(expected,plant);
    }
};
Row read(){
    Row r;
    for(auto& i:r){int b;cin>>b;assert(cin && b>=0 && b<82);i=b;}
    return r;
}
void control(){
    for(I i:{I(1),P-1,(P-1)/2,(P+1)/2}){
        assert(Check::digit<false>(i)==(81*i+P/2)/P);
        assert(Check::digit<true>(i)==(82*i)/P);
    }
    Row w=read(),y=read();int a,d;I s;
    cin>>a>>d>>s;
    Check c(w.data(),y,a,d,d,false);
    for(int k=0;k<9;k++){int i,j;cin>>i>>j;c.add({i,j});}
    cout<<"plant";c.run(-1,s);
}
}
int main(int argc,char** argv){
    rlimit lim{1500,1500};assert(!setrlimit(RLIMIT_CPU,&lim));
    assert(argc==2);
    using namespace direct;
    if(argv[1][0]=='C'){control();return 0;}
    bool rep=argv[1][0]=='B';
    Row y[8];for(auto& r:y)r=read();
    int a,n;string lang;
    Powers h=powers(P0,16807);
    int tried=0;
    while(cin>>lang>>a>>n){
        vector<U> text(n);
        for(auto& x:text){int c;cin>>c;assert(cin && c>=0 && c<a);x=c;}
        if(!rep && lang=="EN"){
            // D, c1, E4, d=3. Add parallel and longer cycles to the
            // preselected pair so the remaining direct test is inexpensive.
            auto w=text.data()+136564;
            Check v(w,y[1],a,3,3,false);
            v.add({22,42});
            Basis b(w,a,3,h,P0,false);
            for(int k=0;k<K;k++){
                int id=b.id[k];
                auto& c=b.cyc[id];
                v.add(vector<int>(c.event,c.event+c.m));
            }
            cout<<"witness";v.run(-1);
        }
        int jobs;cin>>jobs;
        while(jobs--){
            int start,end,q,required;cin>>start>>end>>q>>required;
            int actual=0;
            for(int i=start;i<end;i++){
                auto w=text.data()+i;
                int stop=cut_at(w,rep);
                for(int lag=1;lag<=stop;lag++){
                    bool tail=lag==stop;
                    Case ref(w,a,lag,P0,16807,h,rep,tail?stop:80);
                    Stats stats;
                    ref.search(y[q%4*2],stats,[](I,int){},q>=4,tail?80:lag);
                    if(!stats.exact)continue;
                    actual+=stats.exact;
                    if(tried>=16){cout<<"omitted"<<endl;continue;}
                    ++tried;
                    Check c(w,y[q%4*2],a,lag,tail?80:lag,q>=4);
                    for(int k=0;k<K;k++){
                        int id=ref.basis.id[k];
                        auto& cyc=ref.basis.cyc[id];
                        c.add(vector<int>(cyc.event,cyc.event+cyc.m));
                    }
                    cout<<lang<<" "<<q<<" "<<i<<" "<<lag<<" "<<c.last;
                    c.run(stats.exact);
                    if(cpu()>1470)return 2;
                }
            }
            assert(actual==required);
        }
    }
}
