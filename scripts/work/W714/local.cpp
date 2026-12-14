#include "join.hpp"

struct Local {
    const Setting &s;
    const Text &book,&wire;
    Budget &budget;
    int base,low,high,last=0;
    set<int> offsets;
    I hits=0,inside=0;
    array<I,65> mass{};
    map<int,int> widths;
    set<Text> forms;
    void suffix(int i,const Deck &d,int t,Key &key) {
        ++mass[t];
        last=max(last,t);
        if(t==64) return;
        int r=find(d.begin(),d.end(),wire[t])-d.begin();
        if(!r) return;
        U c=book[i+t], prev=key[c];
        if(prev && prev/2!=r) return;
        if(!prev) for(int v:key) if(v/2==r) return;
        for(int a:{0,1}) if(!prev || a==prev%2) {
            key[c]=r*2+a;
            budget.visit();
            suffix(i,s.move(d,r,a),t+1,key);
        }
        key[c]=prev;
    }
    void run(const Trie &trie) {
        Physical p{s,trie,wire,budget};
        p.walk(s.d,0,0,base,[&](int x,const Deck &d){
            trie.each(x,[&](int i){
                ++hits;
                Key k{};
                Text form;
                int u=0;
                for(int t=0;t<base;++t) {
                    int r=p.ranks[t];
                    int c=book[i+t];
                    if(!k[c]) ++u;
                    k[c]=2*r+p.action[r];
                    int j=t-1;
                    while(j>=0 && book[i+j]!=c) --j;
                    form.push_back(j<0?0:t-j);
                }
                if(offsets.insert(i).second) {
                    inside+=low<=i && i+base<=high;
                    ++widths[u];
                    forms.insert(form);
                }
                suffix(i,d,base,k);
            });
        });
        last=max(last,p.tally.last);
    }
};
int main(int argc,char **argv){
    assert(argc==2);
    int mode=stoi(argv[1]);
    ifstream stream(mode==0?"audit.in":"plus.in",ios::binary);
    ifstream bounds("bounds.txt");
    int low[2],high[2];
    Text books[2]; Trie *tries[2];
    for(int l=0;l<2;++l) {
        bounds>>low[l]>>high[l];
        books[l]=readtext(lang[l]);
        tries[l]=new Trie(books[l],spaceCode[l],24);
    }
    for(int rep=0;rep<=199;++rep) {
        int maximum=0,total=0,inside=0,maxvisits=0,caps=0,matched=0;
        I visits=0;
        for(int c=0;c<12;++c){
            Setting s;
            s.load(stream);
            for(int l=0;l<2;++l){
                Budget b;
                int present=0;
                try {
                    for(int panel=0;panel<2;++panel) {
                        auto w=excerpt(c,panel);
                        Local test{s,books[l],w,b,panel?20:24,low[l],high[l],0,{},0,0,{},{},{}};
                        test.run(*tries[l]);
                        maximum=max(maximum,test.last);
                        total+=test.offsets.size();
                        inside+=test.inside;
                        present+=!test.offsets.empty();
                        if(!rep){
                            cout<<"L "<<c<<' '<<l<<' '<<panel<<' '<<test.last<<' '
                                <<test.offsets.size()<<' '<<test.hits<<' '<<test.inside<<' '<<test.forms.size();
                            for(int t=0;t<=24;++t) cout<<' '<<test.widths[t];
                            cout<<endl;
                        }
                    }
                } catch(int code){++caps;}
                matched+=present==2;
                visits+=b.visits;
                maxvisits=max(maxvisits,int(b.visits));
            }
        }
        cout<<"P "<<rep<<' '<<maximum<<' '<<total<<' '<<inside<<' '<<visits<<' '<<maxvisits<<' '<<caps<<' '<<matched<<endl;
    }
    delete tries[0]; delete tries[1];
}
