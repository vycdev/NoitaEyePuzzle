#include "join.hpp"

void continuation(const Text &book,const Text &wire,int off,const Setting &s,
                  Deck d,int t,Key &key,Budget &budget,array<I,65> &mass){
    if(t>=20) ++mass[t];
    if(t==64) return;
    U l=book[off+t];
    int r=find(d.begin(),d.end(),wire[t])-d.begin();
    if(r==0) return;
    int val=key[l];
    if(val && (val>>1)!=r) return;
    if(!val) for(auto v:key) if((v>>1)==r) return;
    for(int a=0;a<2;++a) if(!val || a==(val&1)){
        budget.visit();
        key[l]=2*r+a;
        continuation(book,wire,off,s,s.move(d,r,a),t+1,key,budget,mass);
    }
    key[l]=val;
}

void frontier(const Setting &s,const Text &book,const Trie &trie,const Text &x,
              const Text &y,int common,bool plant){
    Budget budget;
    array<I,65> mass{};
    int together=0, conditional=-1,cap=0;
    I queries=0;
    try {
        auto side=collect(book,s,trie,y,20,budget);
        set<int> offsets;
        for(auto &hit:side) offsets.insert(hit.off);
        for(int i:offsets){
            Key key{};
            continuation(book,y,i,s,s.d,0,key,budget,mass);
        }
        assert(mass[20]==(I)side.size());
        if(!side.empty()) conditional=0;
        for(int t=24;t>=1;--t){
            if(t>20 && side.empty()) continue;
            auto left=collect(book,s,trie,x,t,budget);
            if(!conditional && supports(book,left,side,t,20,common,budget,queries)) conditional=t;
            if(t<=20 && !together){
                if(t==20) together=conditional>=20?20:0;
                else if(!left.empty()) {
                    auto right=collect(book,s,trie,y,t,budget);
                    if(supports(book,left,right,t,t,common,budget,queries)) together=t;
                }
            }
            if(together && conditional!=0) break;
        }
    } catch (int code) {cap=code;}
    if(plant) {
        assert(!cap && mass[64] && together==20 && conditional==24);
    } else {
        cout<<' '<<cap<<' '<<budget.visits<<' '<<budget.joins<<' '<<queries
            <<' '<<together<<' '<<conditional;
        for(int i=20;i<=64;++i) cout<<' '<<mass[i];
        cout<<endl;
    }
}

int main(){
    auto menu=settings();
    for(int l=0;l<2;++l) {
        auto book=readtext(lang[l]);
        Trie trie(book,spaceCode[l],24), small(book,spaceCode[l],24,512);
        auto plants=readtext("frontier."+lang[l]);
        for(int c=0;c<12;++c) {
            int k=c*128, common=(c%2)?0:2;
            Text a(plants.begin()+k,plants.begin()+k+64),b(plants.begin()+k+64,plants.begin()+k+128);
            frontier(menu[c],book,small,a,b,common,true);
        }
        for(int c=0;c<12;++c) {
            cout<<l<<' '<<c;
            frontier(menu[c],book,trie,excerpt(c,0),excerpt(c,1),c%2?0:2,false);
        }
    }
}
