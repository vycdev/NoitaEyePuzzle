// Second generator: walk the cyclic word one character at a time in each direction.
// Deduplicate by lexicographic sort and compare every byte to the Python result.
#include "audit.hpp"
#include <fstream>
using Shape = array<unsigned char,33>;
static bool covered(const Shape &h){
    for(int d=1;d<=7;d++){
        int q=d==7?0:h[d];
        int i=d;
        while(i<=32 && (h[i-d]+q)%82==h[i])i++;
        if(i>32)return true;
    }
    return false;
}
int main(int argc,char**argv){
    assert(argc==2);
    int packets,n;cin>>packets>>n;
    vector<Shape> menu,old;
    menu.reserve(6000000);
    U total=0;
    for(int i=0;i<n;i++){
        int d;cin>>d;vector<int>w(d);
        for(int&v:w){cin>>v;v%=82;}
        Shape base{};
        for(int j=0;j<=32;j++)base[j]=(82+w[j%d]-w[0])%82;
        old.push_back(base);
        if(d<7)continue;
        for(int dir:{-1,1})for(int start=0;start<d;start++)
        for(int mode=0;mode<2;mode++)for(int q=0;q<82;q++){
            int pos=start,clock=0,shift=82-w[start];Shape h{};
            for(int j=0;j<=32;j++){
                h[j]=(w[pos]+shift)%82;
                pos+=dir;
                bool wrap=pos<0||pos==d;
                if(wrap)pos=pos<0?d-1:0;
                if(mode?wrap:clock+1==d)shift+=q;
                if(++clock==d)clock=0;
            }
            menu.push_back(h);total++;
        }
    }
    sort(old.begin(),old.end());
    sort(menu.begin(),menu.end());
    menu.erase(unique(menu.begin(),menu.end()),menu.end());
    ifstream f(argv[1],ios::binary);
    U reg=0,prog=0,fresh=0;
    for(const Shape &h:menu){
        if(binary_search(old.begin(),old.end(),h))reg++;
        else if(covered(h))prog++;
        else{
            Shape k{};f.read(reinterpret_cast<char*>(k.data()),33);
            assert(f && k==h);fresh++;
        }
    }
    assert(f.peek()==EOF && cin);
    cout<<"["<<total<<","<<menu.size()<<","<<reg<<","<<prog<<","<<fresh<<","<<elapsed()<<"]\n";
}
