#include "audit.hpp"
#include <fstream>
using Row=array<unsigned char,33>;
// Within distance 1 of a free-base schedule? At most two differences
// at distance d are damaged. The first five recover the common drift.
// Three votes per phase then recover its unique original digit.
static bool near(const Row& h,int d){
    int q=0,balance=0;
    for(int j=0;j<5;j++){
        int v=(h[j+d]+82-h[j])%82;
        if(!balance)q=v;
        balance+=(q==v?1:-1);
    }
    if(d==4 && q)return false;
    int bad=0;
    for(int r=0;r<d;r++){
        int x=h[r],y=(h[r+d]+82-q)%82,z=(h[r+2*d]+164-2*q)%82;
        int b=x==y || x==z?x:y;
        for(int j=r;j<=32;j+=d){
            bad+=h[j]!=b;
            if(bad>1)return false;
            b=(b+q)%82;
        }
    }
    return true;
}
int main(int argc,char**argv){
    assert(argc==2);
    int packets,n;cin>>packets>>n;
    vector<Row> menu;
    menu.reserve(n*33*82);
    for(int i=0;i<n;i++){
        int d;cin>>d;vector<int>w(d);
        for(int&v:w)cin>>v;
        for(int j=0;j<=32;j++)for(int x=0;x<82;x++){
            Row h{};
            int a=j? w[0]%82:x;
            for(int t=0;t<=32;t++){
                int v=t==j?x:w[t%d];
                h[t]=(v+82-a)%82;
            }
            menu.push_back(h);
        }
    }
    U nominal=menu.size();
    sort(menu.begin(),menu.end());
    menu.erase(unique(menu.begin(),menu.end()),menu.end());
    ifstream f(argv[1],ios::binary);
    U overlap=0;
    for(const Row&h:menu){
        Row k{};f.read(reinterpret_cast<char*>(k.data()),33);
        assert(f && k==h);
        overlap+=near(h,2)||near(h,3)||near(h,4);
    }
    assert(f.peek()==EOF && cin);
    cout<<"["<<nominal<<","<<menu.size()<<","<<overlap<<","<<elapsed()<<"]\n";
}
