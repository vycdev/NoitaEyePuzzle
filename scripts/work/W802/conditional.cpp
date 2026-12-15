#include "core.hpp"
int main(){
    Menu m;make_menu(m,START);
    Decks B;get(B);
    Rows x;
    while(fread(&x,sizeof(x),1,stdin)==1){
        Scanner sc(x);
        auto scores=sc.score(B,m);
        auto r=*max_element(scores.begin(),scores.end());
        for(auto s:scores) assert(s.a>=0);
        cout<<r.a<<" "<<r.b<<endl;
    }
}
