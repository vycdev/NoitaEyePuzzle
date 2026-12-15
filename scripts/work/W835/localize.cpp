#include "core.hpp"
int main(){
    for(int l=0;l<2;++l){
        auto b=readtext(lang[l]);
        vector<int> starts;
        for(int i=0;i+64<=int(b.size());++i)if(i==0||b[i-1]==spaceCode[l])starts.push_back(i);
        Library lib(b,starts,64);
        Model models[12];
        vector<I> states[12];
        for(int c=0;c<12;++c) {
            Model &m=models[c];
            m.n=83;
            cin>>m.seed>>m.extra;
            for(auto &x:m.deck){int j;cin>>j;x=j;}
            states[c]=jump_table(m.seed,83,64);
        }
        int trials;
        cin>>trials;
        for(int j=0;j<trials;++j){
            int id,off[2];cin>>id>>off[0]>>off[1];
            Key key;
            for(auto &x:key){int v;cin>>v;x=v;}
            array<Text,2> wire{Text(64),Text(64)};
            for(auto &w:wire)for(auto &x:w){int v;cin>>v;x=v;}
            assert(cin);
            vector<int> aliases[2];
            for(int s=0;s<2;++s)for(int i:starts)
                if(equal(b.begin()+i,b.begin()+i+64,b.begin()+off[s]))aliases[s].push_back(i);
            for(int c=0;c<12;++c){
                Budget a,budget;
                Times t;
                cout<<lang[l]<<" "<<j<<" "<<c<<" "<<(c==id)<<" "<<aliases[0].size()*aliases[1].size();
                int counts[3]={},paths[3]={};
                for(int tier=0;tier<3;++tier){
                    int u=tier==0?24:tier==1?40:64;
                    int v=tier==0?20:u;
                    auto z=test(lib,models[c],wire,u,v,a,budget,states[c],t);
                    counts[tier]=z.pairs.size();
                    paths[tier]=z.joins[0];
                    if(c==id){
                        for(int x:aliases[0])for(int y:aliases[1])assert(z.pairs.count({x,y}));
                        for(int s:{0,1}){
                            Hit want{};want.off=off[s];
                            for(int p=0;p<(s?v:u);++p){
                                int name=b[off[s]+p];
                                want.key[name]=key[name];
                            }
                            auto &hits=z.hits[s];
                            assert(any_of(hits.begin(),hits.end(),[&](auto &h){return same_hit(h,want);}));
                        }
                    }
                    if(z.pairs.empty())break;
                }
                for(int x:counts)cout<<" "<<x;
                for(int x:paths)cout<<" "<<x;
                cout<<" "<<a.visits<<" "<<a.joins<<endl;
            }
        }
    }
}
