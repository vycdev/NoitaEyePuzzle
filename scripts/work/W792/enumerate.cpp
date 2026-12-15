// Exhaust every letter-level choice using W738's grouping list. G has at
// most one allowed value per used card and unused entries are unconstrained.
#include <cassert>
#include <array>
#include <iostream>
#include <vector>
using namespace std;
struct Book { int letter[7], tag[7]; };
struct Row { int a,s,o,g,d; };
int main(){
    int n, count, packets;
    cin>>n>>count>>packets; assert(n==4 || n==7);
    int q=(n-1)/3;
    vector<Book> books(count);
    for(Book& b:books){
        for(int i=0;i<n;++i) cin>>b.letter[i];
        for(int i=0;i<n;++i) cin>>b.tag[i];
    }
    for(int k=0;k<packets;++k){
        int m; cin>>m;
        vector<Row> rows(m);
        for(auto& e:rows) cin>>e.a>>e.s>>e.o>>e.g>>e.d;
        assert(cin);
        long long solutions=0;
        for(auto& b:books) for(int l=0;l<(1<<q);++l)
        for(int id=0;id<(q==1?9:81);++id){
            int h[4]={id%3,id/3%3,id/9%3,id/27};
            int correction[8]={};
            bool good=true;
            for(const Row& e:rows){
                int pick=(l>>b.letter[e.s])&1;
                int value=1+(6+b.tag[e.a]-h[q*pick+b.letter[e.o]]-e.d)%3;
                if(correction[e.g] && correction[e.g]!=value){good=false;break;}
                correction[e.g]=value;
            }
            solutions+=good;
        }
        cout<<solutions<<"\n";
    }
}
