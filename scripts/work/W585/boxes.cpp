// Joint feasibility in a union of boxes of possible carries, with no witness paths.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
using Order=array<int,6>;
using Box=array<unsigned short,9>;
constexpr int CAP=50000;
unsigned short move_[2][9][165][1024];
int n,T,wire[9][135];
bool allowed[83];

void init(){
    for(int d:{1,4,2,8,5,7}){
        int inv=1;
        while(inv*d%83!=1) ++inv;
        for(int x=-82;x<=82;x++){
            auto &a=move_[0][d][x+82], &b=move_[1][d][x+82];
            for(int h=0;h<10;h++){
                for(int p=0;p<83;p++) if(allowed[p]){
                    int z=d*p+h-x;
                    if(z%83==0) a[1<<h]|=1<<(z/83);
                }
            }
            for(int mask=1;mask<1024;mask++){
                a[mask]=a[mask&-mask]|a[mask&(mask-1)];
                for(int h=0;h<10;h++) if(mask>>h&1){
                    int p=(x+166-h)*inv%83;
                    if(allowed[p]) b[mask]|=1<<((d*p+h-x)/83);
                }
                assert(a[mask]==b[mask] && a[mask]<1024);
            }
        }
    }
}

struct Summary {
    int peak=1,cap=-1;
    vector<int> ends;
};

Summary run(const Order &order,bool fixed){
    Summary result;
    Box initial;
    initial.fill(1);
    vector<Box> boxes={initial};
    for(int t=0;t<T;t++){
        int d=order[t%6];
        auto m=move_[fixed][d];
        set<Box> unique;
        for(auto &x:boxes){
            for(int a=0;a<83;a++){
                // a indexes one common residual class, relative to a different
                // panel in each replay. All compatible ranks are projected out.
                int shift=(wire[fixed?n-1:0][t]-a+83)%83;
                Box z={};
                int common=0;
                bool ok=true;
                for(int j=0;j<n;j++){
                    int i=fixed?n-1-j:j;
                    z[i]=m[82+wire[i][t]-shift][x[i]];
                    if(!z[i]) {ok=false; break;}
                    common|=z[i];
                }
                if(!ok) continue;
                if(!fixed){
                    int k=__builtin_ctz(common);
                    for(int i=0;i<n;i++) z[i]>>=k;
                }
                unique.insert(z);
                if(int(unique.size())>CAP){
                    result.cap=t;
                    return result;
                }
            }
        }
        if(unique.empty()){
            result.ends.push_back(t);
            int spread=(82*d+8+82)/83;
            initial.fill((1<<(spread+1))-1);
            boxes={initial};
        }else{
            result.peak=max(result.peak,int(unique.size()));
            boxes.assign(unique.begin(),unique.end());
        }
    }
    return result;
}

int main(){
    for(bool &x:allowed) cin>>x;
    init();
    int all;
    while(cin>>n>>T>>all){
        for(int j=0;j<n;j++) for(int t=0;t<T;t++) cin>>wire[j][t];
        Order order=all?Order{1,2,4,5,7,8}:Order{1,4,2,8,5,7};
        do{
            Summary a=run(order,false),b=run(order,true);
            int end=min(a.cap<0?T:a.cap,b.cap<0?T:b.cap);
            auto first=lower_bound(a.ends.begin(),a.ends.end(),end);
            auto second=lower_bound(b.ends.begin(),b.ends.end(),end);
            assert(equal(a.ends.begin(),first,b.ends.begin(),second));
            cout<<a.peak<<' '<<b.peak<<' '<<end;
            for(auto i=a.ends.begin();i!=first;i++) cout<<' '<<*i;
            cout<<'\n';
        }while(all && next_permutation(order.begin(),order.end()));
    }
}
