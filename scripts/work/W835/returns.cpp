#include "core.hpp"
#include <memory>

struct Round {
    Model game;
    Deck cards;
    Inverse inverse;
    const vector<I> &jumps;
    Round(const Model &m,const vector<I> &states):game(m),cards(m.deck),inverse(m.deck),jumps(states){}
    int emit(int code){
        int r=code/2;
        int x=cards[r];
        assert(inverse.pos[x]==r && r!=0);
        game.move(cards,game.seed,r,code%2);
        inverse.step(r,code%2,83,game.extra,jumps);
        assert(cards==inverse.at && game.seed==jumps[inverse.spent]);
        return x;
    }
    bool same(const Round &b)const{
        bool costs=inverse.spent==b.inverse.spent;
        assert(costs==(game.seed==b.game.seed));
        return costs && cards==b.cards;
    }
};
int main(){
    for(int q=1;q<=4*81;++q)assert(jump(1,q)!=1);
    int n;
    cin>>n;
    vector<Model> cells;
    vector<vector<I>> raw;
    while(n--){
        Model m{};m.n=83;
        cin>>m.seed>>m.extra;
        for(auto &c:m.deck){int j;cin>>j;c=j;}
        cells.push_back(m);
        raw.push_back(jump_table(m.seed,83,80));
    }
    int id,edit,letters;
    while(cin>>id>>edit>>letters){
        Key original{},paired{};
        for(int i=0;i<letters;++i){int v,b;cin>>v>>b;original[i]=v;paired[i]=b;}
        int left[80],right[80];
        for(auto &v:left)cin>>v;
        copy(left,left+80,right);
        for(int j=20;j<20+edit;++j)cin>>right[j];
        assert(cin && left[20]!=right[20]);
        for(int law=0;law<6;++law){
            Key key=original;
            for(int j=0;j<letters;++j){
                int r=key[j]/2;
                if(law){
                    int side[]={0,0,1,int(r>=42),int(r<=41),paired[j]};
                    key[j]=2*r+side[law];
                }
            }
            Round a(cells[id],raw[id]),b(cells[id],raw[id]);
            bool same[80]={},costs=false,restore=false;
            for(int t=0;t<80;++t){
                same[t]=a.emit(key[left[t]])==b.emit(key[right[t]]);
                if(t<20)assert(same[t] && a.same(b));
                if(t==20)assert(!same[t] && !a.same(b));
                if(t==19+edit){
                    costs=a.inverse.spent==b.inverse.spent;
                    restore=a.same(b);
                }
                if(t>=20+edit)assert(restore==a.same(b));
            }
            int u=41,v=41;
            for(int j=1;j<=40;++j){
                auto p=same+20+j;
                if(u==41 && find(p,p+4,false)==p+4)u=j;
                if(v==41 && find(p,p+13,false)==p+13)v=j;
            }
            cout<<u<<" "<<v<<" "<<costs<<" "<<restore<<" ";
        }
        cout<<"\n";
    }
}
