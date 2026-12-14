#include "deck.hpp"

int main(){
    auto menu=settings(2400);
    for(int small=0;small<=1;++small){
        string name=small?"restricted":"full";
        ifstream input(name+".txt");
        Trie *trie[2];
        for(int l=0;l<2;++l) trie[l]=new Trie(readtext(lang[l]),spaceCode[l],24,small?512:0);
        I total=0,counts=0,local[2]={},both=0;
        int n=small?2400:12;
        for(int k=0;k<n;++k) for(int l=0;l<2;++l){
            Budget budget;
            int rep; string label;
            I visits,joins,x;
            input>>rep>>label>>visits>>joins;
            assert(input && rep==k/12 && label.substr(label.size()-2)==lang[l]);
            for(int j=0;j<6;++j) { input>>x; assert(!x); }
            bool possible=true;
            for(int panel=0;panel<2;++panel){
                auto wire=excerpt(k,panel);
                int depth=panel?20:24;
                Physical check{menu[k],*trie[l],wire,budget};
                I hits=0;
                check.walk(menu[k].d,0,0,depth,[&](int v,const Deck &){
                    trie[l]->each(v,[&](int){++hits;});
                });
                assert(hits==check.tally.mass[depth]);
                local[panel]+=hits;
                possible=possible && hits;
                for(auto &a:{check.tally.paths,check.tally.mass})
                    for(int i=0;i<=depth;++i) {
                        input>>x;
                        assert(input && x==a[i]);
                        ++counts;
                    }
            }
            both+=possible;
            assert(!possible && !joins && visits==budget.visits);
            total+=visits;
        }
        string spare;
        assert(!(input>>spare));
        cout<<name<<" cells "<<2*n<<" prefix entries "<<counts<<" transitions "<<total
            <<" E1 E4 local offset-paths "<<local[0]<<' '<<local[1]<<" both "<<both<<endl;
        delete trie[0]; delete trie[1];
    }
}
