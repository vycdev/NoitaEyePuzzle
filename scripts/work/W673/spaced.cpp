#define W673_SPACED
#include "lattice.h"
#include <random>
using namespace std;
struct Spec{int k; Word v;};
int main(){
    init();
    mt19937 gen(67313);
    int n,m;
    cin>>n>>m;
    vector<Spec> panels(n);
    for(auto &r:panels){
        cin>>r.k;
        for(int& x:r.v)cin>>x;
    }
    vector<array<int,83>> labels(m);
    for(auto& d:labels)for(int &x:d)cin>>x;
    int index,side,firstrev,lastrev,plants=0;
    I total=0;
    while(cin>>index>>side>>firstrev>>lastrev){
        for(I& x:jumps)cin>>x;
        load();
        for(int t=0;t<100;t++){
            I s=1+gen()%(p-1);
            int law=t%2;
            Word v;
            for(int j=0;j<9;j++)v[j]=draw(law,s*jumps[j]%p,83);
            int seen=0;
            test(v,law,0,82,false,[&](I z){seen+=z*a%p==s;});
            assert(seen==1);
            plants++;
        }
        for(const auto& r:panels){
            if(r.k*side<0)continue;
            for(int trial=0;trial<m;trial++){
                for(int rev=firstrev;rev<=lastrev;rev++){
                    Word v;
                    for(int j=0;j<9;j++)v[j]=labels[trial][r.v[rev?8-j:j]];
                    for(int law=0;law<2;law++){
                        test(v,law,0,82,false,[&](I seed){
                            cout<<"hit "<<index<<" "<<r.k<<" "<<trial<<" "<<rev<<" "<<law<<" "<<seed<<endl;
                        });
                        total++;
                    }
                }
            }
        }
        if(index%32==0)cerr<<"Through schedule "<<index<<endl;
    }
    cout<<"summary "<<total<<" "<<plants<<endl;
}
