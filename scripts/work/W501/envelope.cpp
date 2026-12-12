// Bound the LR envelope by splitting each likelihood ratio across adjacent
// grid knots (increases information) and pooling within bins (loses it).
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
struct Mass { double p=0,q=0; };
using Table = map<int,Mass>;
constexpr int scale=128;
struct Dist {
    int lo=0;
    vector<Mass> a={{1,1}};
    void step(const Table& row){
        int l=row.begin()->first,h=row.rbegin()->first;
        vector<Mass> b(a.size()+h-l);
        for(auto kv:row){
            auto *to=b.data()+kv.first-l;
            for(const auto &x:a){
                to->p+=x.p*kv.second.p;
                to->q+=x.q*kv.second.q;
                ++to;
            }
        }
        lo+=l;
        a.swap(b);
    }
    double roc(){
        double left=1./12,miss=0;
        // Only W-supported observations supplied. Zero-cost mass is
        // automatically accepted. The rest are grouped observable events.
        sort(a.begin(),a.end(),[](Mass x,Mass y){
            if(!x.p || !y.p)return x.p>y.p;
            return x.q*y.p<y.q*x.p;
        });
        for(auto x:a)if(x.p>0 && x.q>0){
            double f=min(left/x.q,1.);
            left-=f*x.q;
            miss+=(1-f)*x.p;
        }
        return 1-miss;
    }
};
int main(){
    cout<<setprecision(16);
    string name;
    while(cin>>name){
        Dist refined,coarse;
        for(int i=8;i>=0;i--){
            int n;cin>>n;
            Table hi,low;
            double sum=0;
            while(n--){
                double p,q;cin>>p>>q;
                sum+=p;
                if(q==0)continue;
                double ratio=q/p;
                int j=floor(log2(ratio)*scale);
                double l=exp2(double(j)/scale),u=exp2(double(j+1)/scale);
                double y=clamp((ratio-l)/(u-l),0.,1.);
                hi[j].p+=p*(1-y);hi[j].q+=p*(1-y)*l;
                hi[j+1].p+=p*y;hi[j+1].q+=p*y*u;
                low[j].p+=p;low[j].q+=q;
            }
            if(abs(sum-1)>1.e-9 || hi.empty())return 2;
            refined.step(hi);coarse.step(low);
            if(i==4 || i==0){
                auto a=refined,b=coarse;
                cout<<name<<"_"<<9-i<<" "<<b.roc()<<" "<<a.roc()<<endl;
            }
        }
    }
}
