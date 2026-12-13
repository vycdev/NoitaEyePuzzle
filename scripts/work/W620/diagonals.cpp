// Count all equalities on sixteen parallel alignments. Invalid starts are
// masked out even where two book sections occupy contiguous memory.
#include <algorithm>
#include <cassert>
#include <cstring>
#include <iostream>
#include <vector>
using namespace std;
using Byte=unsigned char;
using V=Byte __attribute__((ext_vector_type(16)));
V get(const Byte *x){
    V y;
    memcpy(&y,x,sizeof y);
    return y;
}
int main(){
    int nb,np;
    cin>>nb>>np;
    vector<Byte> book(144,255),m24(144),m40(144);
    for(int i=0;i<nb;++i){
        int n;cin>>n;
        for(int j=0;j<n;++j){
            int x;cin>>x;
            book.push_back(x);
            m24.push_back(j+24<=n?255:0);
            m40.push_back(j+40<=n?255:0);
        }
    }
    int lim=book.size();
    book.resize(lim+160,255);
    m24.resize(lim+160);m40.resize(lim+160);
    for(int q=0;q<np;++q){
        int n;cin>>n;
        assert(n>=40 && n<=135);
        vector<V> p(n);
        for(int i=0;i<n;++i){int x;cin>>x;p[i]=(Byte)x;}
        V best24{},best40{};
        for(int start=0;start<lim;start+=16){
            V matched[135],a{},b{};
            for(int i=0;i<n;++i){
                // SIMD equality returns all ones. Subtract to add one.
                V same=(V)(get(book.data()+start+i)==p[i]);
                matched[i]=same;
                a-=same;
                b-=same;
                if(i>=24)a+=matched[i-24];
                if(i>=40)b+=matched[i-40];
                if(i>=23){
                    V score=a&get(m24.data()+start+i-23);
                    best24=score>best24?score:best24;
                }
                if(i>=39){
                    V score=b&get(m40.data()+start+i-39);
                    best40=score>best40?score:best40;
                }
            }
        }
        int a=0,b=0;
        for(int j=0;j<16;++j){
            a=max(a,int(best24[j]));b=max(b,int(best40[j]));
        }
        cout<<a<<" "<<b<<'\n';
    }
}
