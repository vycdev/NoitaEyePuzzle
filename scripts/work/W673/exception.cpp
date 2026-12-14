#include "lattice.h"
#include <numeric>
#include <random>
using namespace std;
// Expand the complete one-substitution sphere in label space. No
// replacement can generate a deal if two of its entries are equal.
template<class Report>void search(Word v,int law,int deal,Report report){
    int freq[83]={},excess=0;
    for(int x:v)excess+=freq[x]++>0;
    if(deal && excess>1)return;
    for(int i=0;i<9;i++){
        int old=v[i];
        if(deal && excess && freq[old]==1)continue;
        for(int x=0;x<83;x++){
            if(x==old || (deal && freq[x]))continue;
            v[i]=x;
            test(v,law,0,82,deal,[&](I seed){report(i,x,seed);});
        }
        v[i]=old;
    }
}
int main(){
    load();init();
    mt19937 gen(67311);
    int ok=0;
    for(int deal=0;deal<2;deal++)for(int law=0;law<2;law++)for(int r=0;r<90;r++){
        I seed=1+gen()%(p-1),s=seed;
        Word v;
        if(deal){
            int d[83];iota(d,d+83,0);
            for(int j=82;j>0;j--){
                s=s*a%p;
                swap(d[j],d[draw(law,s,j+1)]);
            }
            copy(d+74,d+83,v.begin());
        }else{
            for(auto& x:v){s=s*a%p;x=draw(law,s,83);}
        }
        int i=r%9,x=v[i];
        v[i]=r<45 && v[(i+1)%9]!=x?v[(i+1)%9]:(x+11)%83;
        int seen=0;
        search(v,law,deal,[&](int u,int y,I z){seen+=u==i&&y==x&&z==seed;});
        assert(seen==1);ok++;
    }
    cout<<"plants "<<ok<<endl;
    int rows;cin>>rows;
    vector<pair<int,Word>> panels(rows);
    for(auto& r:panels){
        cin>>r.first;
        for(auto& x:r.second)cin>>x;
    }
    int trial;
    while(cin>>trial){
        Word order;for(auto& x:order)cin>>x;
        for(const auto& r:panels){
            Word v;
            for(int i=0;i<9;i++)v[i]=r.second[order[i]];
            for(int rev=0;rev<2;rev++){
                for(int law=0;law<2;law++)for(int deal=0;deal<2;deal++){
                    search(v,law,deal,[&](int pos,int y,I seed){
                        cout<<"hit "<<trial<<" "<<r.first<<" "<<rev<<" "<<law<<" "<<deal<<" "<<pos<<" "<<y<<" "<<seed<<endl;
                    });
                }
                reverse(v.begin(),v.end());
            }
        }
        if(trial%100==0)cerr<<"Through packet "<<trial<<endl;
    }
}
