#include "lattice.h"
#include <numeric>
#include <unordered_map>
#include <map>
#include <random>
using namespace std;

using Key=uint64_t;
struct Origin{
    int n,back,law,reset,rev,offset;
};
Key pack(const Word& v){
    Key x=0;
    for(int y:v)x=(x<<7)|y;
    return x;
}
using Table=unordered_multimap<Key,Origin>;
I prepare(Table &index){
    int d[83];iota(d,d+83,0);
    I s0=234899046;
    I s=s0;
    for(int i=82;i;i--){
        s=s*a%p;
        swap(d[i],d[draw(1,s,i+1)]);
    }
    Word c0={50,80,36,76,63,34,27,77,33};
    assert(equal(c0.begin(),c0.end(),d+74));
    I end=s;
    I windows=0;
    for(int n:{83,74})for(int back=0;back<2;back++)for(int law=0;law<2;law++)for(int reset=0;reset<2;reset++){
        vector<int> cards(d,d+n),stream=cards;
        s=back?s0*a%p:end;
        for(int r=0;r<256;r++){
            if(reset){
                if(n==83)iota(cards.begin(),cards.end(),0);
                else copy(d,d+n,cards.begin());
            }
            for(int i=n-1;i;i--){
                s=s*(back?inv:a)%p;
                swap(cards[i],cards[draw(law,s,i+1)]);
            }
            stream.insert(stream.end(),cards.begin(),cards.end());
        }
        for(int pos=0;pos+9<=int(stream.size());pos++){
            Word v;
            copy_n(stream.begin()+pos,9,v.begin());
            for(int rev=0;rev<2;rev++){
                index.emplace(pack(v),Origin{n,back,law,reset,rev,pos});
                windows++;
                reverse(v.begin(),v.end());
            }
        }
    }
    return windows;
}
int main(){
    load();init();
    Table index;
    index.reserve(700000);
    I nw=prepare(index);
    int n,m;cin>>n>>m;
    vector<Word> vs(n);vector<int> extra(n);
    for(int i=0;i<n;i++){
        cin>>extra[i];
        for(auto& x:vs[i])cin>>x;
    }
    I tests=0;
    for(int trial=0;trial<m;trial++){
        int mapto[83];
        for(int &x:mapto)cin>>x;
        for(int i=0;i<n;i++){
            Word v;
            for(int j=0;j<9;j++)v[j]=mapto[vs[i][j]];
            auto it=index.equal_range(pack(v));
            for(auto iter=it.first;iter!=it.second;++iter){
                const auto& o=iter->second;
                cout<<"pack "<<trial<<" "<<i<<" "<<o.n<<" "<<o.back<<" "<<o.law<<" "<<o.reset<<" "<<o.rev<<" "<<o.offset<<"\n";
            }
            if(!extra[i])continue;
            Word tmp=v;sort(tmp.begin(),tmp.end());
            bool distinct=adjacent_find(tmp.begin(),tmp.end())==tmp.end();
            for(int rev=0;rev<2;rev++){
                for(int law=0;law<2;law++)for(int deal=0;deal<=distinct;deal++){
                    test(v,law,0,82,deal,[&](I z){
                        cout<<"all "<<trial<<" "<<i<<" "<<law<<" "<<deal<<" "<<rev<<" "<<z<<"\n";
                    });
                    tests++;
                }
                reverse(v.begin(),v.end());
            }
        }
    }
    // A held-out window from each path and width for direct replay.
    for(const auto& item:index){
        const auto& o=item.second;
        if(o.offset==113*o.n-4)cout<<"sample "<<o.n<<" "<<o.back<<" "<<o.law<<" "<<o.reset<<" "<<o.rev<<" "<<o.offset<<" "<<item.first<<"\n";
    }
    cout<<"summary "<<nw<<" "<<tests<<"\n";
}
