#define AS_LIBRARY
#include "edit.cpp"
#include <cmath>
#include <numeric>
#include <set>

// All variables have units 1/10000. Diagonal scale changes projection
// geometry only. The final claims use the integer oracle, not the projection.
constexpr int B=900,E=901,H=902;
using Point=array<double,903>;
Point metric;
struct Cut{
    vector<pair<int,int>> terms;
    double rhs=0,norm=0;
    void append(int j,int v){
        if(!v) return;
        terms.emplace_back(j,v);
        norm+=double(v)*v*metric[j];
    }
    void project(Point& x)const{
        double gap=rhs;
        for(auto [j,c]:terms) gap-=c*x[j];
        if(gap<=0)return;
        for(auto [j,c]:terms) x[j]+=1.25*gap*c*metric[j]/norm;
    }
};
vector<Cut> plane;
set<Row> added;
void trace(const Row& x,const Row& best,const Row& cut,const Row& r,int b,int h){
    int i=max_element(best.begin(),best.begin()+x.size()+1)-best.begin();
    int top=best[i];
    bool after=false;
    Row coeff(903);
    coeff[H]=1;
    int rhs=0;
    while(i>0){
        int value=after?cut[i]:best[i];
        if(value==0) break;
        if(!after && best[i]>cut[i]){
            int seen[900]={},delta=0;
            bool found=false;
            for(int j=i-2;j>=0;j-=2){
                int t=30*x[j]+x[j+1];
                delta-=b;
                ++coeff[B];
                if(!seen[t]++){
                    delta+=r[t];
                    ++coeff[t];
                    rhs+=scale;
                }
                if(cut[j]+delta==value){
                    after=true;i=j;found=true;break;
                }
            }
            assert(found);continue;
        }
        after=false;
        if(value==best[i-1]-h){--i;++coeff[E];continue;}
        bool found=false;
        for(int k=0;k<=min(i,3);k++){
            int e=k?1:2;
            if(value==best[i-k]+scale-b-e*h){
                ++coeff[B];coeff[E]+=e;rhs+=scale;
                i-=k;found=true;break;
            }
        }
        assert(found);
    }
    long long check=rhs-1LL*b*coeff[B]-1LL*h*coeff[E];
    for(int j=0;j<900;j++)check-=1LL*coeff[j]*(scale-r[j]);
    assert(check==top);
    coeff.push_back(rhs);
    if(!added.insert(coeff).second)return;
    Cut c;
    c.rhs=rhs;
    for(int j=0;j<=H;j++) c.append(j,coeff[j]);
    plane.push_back(std::move(c));
}

int main(){
    ios::sync_with_stdio(false);
    int n;cin>>n;
    Book book(n);
    for(Row& x:book){
        int size;cin>>size;x.resize(size);
        for(int& v:x)cin>>v;
    }
    Point x{};
    for(auto& v:x) cin>>v;
    metric.fill(1);
    metric[B]=.004;metric[E]=.25;metric[H]=.5;
    Cut cap;
    for(int j=0;j<900;j++)cap.append(j,-1);
    cap.append(B,-507);cap.append(E,-20);cap.append(H,-9);
    cap.rhs=-427*scale;
    Row r(900);
    int record=-100000;
    for(int iter=0;iter<180;++iter){
        for(int j=0;j<900;j++) r[j]=scale-lround(x[j]);
        int b=lround(x[B]),h=lround(x[E]);
        int high=price(book,r,b,h,trace);
        int weight=900*scale-accumulate(r.begin(),r.end(),0);
        int need=429*scale-507*b-weight-9*high;
        int bound=(int)ceil(double(need)/h);
        if(bound>record){
            record=bound;
            cout<<iter<<' '<<plane.size()<<' '<<bound<<' '<<b<<' '<<h<<' '<<high<<' '<<weight;
            for(int v:r)cout<<' '<<scale-v;
            cout<<endl;
        }
        if(record>20)break;
        for(int pass=0;pass<25;pass++){
            for(const auto& c:plane)c.project(x);
            cap.project(x);
            for(int j=0;j<900;j++) x[j]=clamp(x[j],0.,10000.);
            x[B]=clamp(x[B],200.,9500.);
            x[E]=clamp(x[E],10000.,80000.);
            x[H]=max(0.,x[H]);
        }
    }
}
