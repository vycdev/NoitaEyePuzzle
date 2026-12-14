#include "pieces.hpp"
void solve(int l,int c,const Text &book,const Setting &s,const Trie &trie,const Pieces &dict,
           const Text &x,const Text &y,int width){
    Budget b;
    auto right=collect(book,s,trie,y,y.size(),b);
    // Compare the same ordering of E4 hits even on positive toy controls.
    sort(right.begin(),right.end(),[](auto &a,auto &b){
        return tie(a.off,a.key)<tie(b.off,b.key);
    });
    Splice j{s,dict,x,width,b,{}, {}, {}, {}, {}};
    int cap=0;
    try{ j.run(right); }catch(int e){cap=e;}
    cout<<l<<' '<<c<<' '<<cap<<' '<<b.visits<<' '<<b.joins<<' '<<right.size()
        <<' '<<j.longest<<' '<<j.offsets<<' '<<j.histories<<' '<<j.passed<<' '<<j.found<<endl;
}
int main(int argc,char **argv){
    assert(argc==3);
    int audit=stoi(argv[1]);
    auto menu=settings();
    if(stoi(argv[2])) {
        int l,c,m,n,sep;
        string source,a,b;
        while(cin>>l>>c>>m>>n>>sep>>source>>a>>b) {
            Text x,y,txt;
            for(auto v:source) txt.push_back(v-'A');
            for(auto v:a) x.push_back(v-'!');
            for(auto v:b) y.push_back(v-'!');
            solve(l,c,txt,menu[c],Trie(txt,sep,n,0,n,false),Pieces(txt,audit),x,y,sep+1);
        }
    }else for(int l=0;l<2;++l) {
        auto book=readtext(lang[l]);
        Trie trie(book,spaceCode[l],20,0,20,false);
        Pieces fragments(book,audit);
        for(int c=0;c<12;++c){
            auto a=excerpt(c,0),b=excerpt(c,1);
            a.resize(24); b.resize(20);
            solve(l,c,book,menu[c],trie,fragments,a,b,spaceCode[l]+1);
        }
    }
}
