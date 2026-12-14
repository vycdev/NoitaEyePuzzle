#include "join.hpp"

int main(){
    auto menu=settings();
    for(int l=0;l<2;++l) for(int strip=0;strip<2;++strip){
        auto book=readtext(lang[l]);
        if(strip) book.erase(remove(book.begin(),book.end(),spaceCode[l]),book.end());
        for(int p=0;p<2;++p) {
            int depth=p?20:24;
            Trie trie(book,spaceCode[l],depth,0,depth,false);
            for(int c=0;c<12;++c) for(int f:{0,1}) {
                auto w=excerpt(c,p);
                Budget b;
                Physical walk{menu[c],trie,w,b};
                walk.freeActions=f;
                set<int> offsets;
                I count=0,original=0;
                walk.walk(menu[c].d,0,0,depth,[&](int x,const Deck &){
                    trie.each(x,[&](int i){
                        ++count;
                        offsets.insert(i);
                        if((!i || book[i-1]==spaceCode[l]) && i+64<=(int)book.size()) ++original;
                    });
                });
                cout<<l<<' '<<strip<<' '<<p<<' '<<c<<' '<<f<<' '<<book.size()-depth+1<<' '
                    <<walk.tally.last<<' '<<offsets.size()<<' '<<count<<' '<<original<<' '<<b.visits<<endl;
            }
        }
    }
}
