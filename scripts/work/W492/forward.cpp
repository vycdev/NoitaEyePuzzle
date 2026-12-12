// Independent physical enumeration for the move-only arm.
#define main archived_main
#include "../../tc1481_oracle.cpp"
#undef main
#include <ctime>
struct Direct {
    Rows c,k;
    Deck id;
    std::array<Deck,2> moves;
    int second=0;
    bool first(size_t t,Deck d,const Names& names,int r) {
        if(t==c[0].size()){
            for(int i=0;i<7;i++)for(int j=0;j<7;j++)if(i!=j){
                second++;
                if(consistent(c,k,{i,j},moves,id,1,0,id,names))return true;
            }
            return false;
        }
        for(int a=0;a<2;a++){
            if(k[0][t]!=-1&&k[0][t]!=a)continue;
            Names n=names;
            if(!n.bind(d[a?r:0],c[0][t]))continue;
            Deck e;
            for(int i=0;i<7;i++)e[moves[a][(i+1)%7]]=d[i];
            if(first(t+1,e,n,r))return true;
        }
        return false;
    }
};
int main(){
    std::vector<Deck> catalogue;
    Deck p;std::iota(p.begin(),p.end(),0);
    do{
        int moved=0;bool inv=true;
        for(int i=0;i<7;i++){moved+=p[i]!=i;inv&=p[p[i]]==i;}
        if(!moved||moved==3||(moved==4&&inv))catalogue.push_back(p);
    }while(std::next_permutation(p.begin(),p.end()));
    if(catalogue.size()!=176)return 1;
    int n;std::cin>>n;
    while(n--){
        int hosts;std::cin>>hosts;
        if(hosts!=2)return 2;
        Direct t;t.id=p;
        for(int h=0;h<2;h++){
            int l;std::cin>>l;
            Row x(l),y(l);
            for(auto &g:x)std::cin>>g;
            for(auto &a:y)std::cin>>a;
            t.c.push_back(x);t.k.push_back(y);
        }
        double start=double(clock())/CLOCKS_PER_SEC;
        int visits=0;
        bool sat=false;
        for(int r=1;r<7&&!sat;r++)for(auto &x:catalogue){
            if(sat)break;
            for(auto &y:catalogue){
                visits++;t.moves={x,y};
                if(t.first(0,p,Names(),r)){sat=true;break;}
            }
        }
        std::cout<<sat<<" "<<visits<<" "<<t.second<<" "<<double(clock())/CLOCKS_PER_SEC-start<<"\n";
    }
}
