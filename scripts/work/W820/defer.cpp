#include "fill.hpp"

int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Case a;
    int rows,mmax,trials;
    U limit;
    while(cin>>rows>>mmax>>limit>>trials && read(a)){
        Instance p(a,false),r(a,true);
        assert(p.graphs==r.graphs);
        Mask hard=p.subset(rows,mmax);
        Budget b{0,limit},c{0,limit};
        int upper=-1,status=-1,attempts=0;
        Book book;
        if(p.k<0 || p.k*p.upper<countbits(p.active)){status=0;}
        else if(p.k==0){status=1;}
        else{
            try {
                Maximum first(p,b,false),second(r,c,true);
                int u=first.dp(hard,p.k);
                if(u<countbits(p.active)){
                    assert(second.dp(hard,r.k)==u);
                    status=0;
                }
                upper=u;
            }catch(Limit&){}
            if(status<0){
                Fill fill(p);
                book=fill.find(trials,attempts);
                if(!book.empty())status=1;
            }
        }
        cout<<p.forced<<' '<<p.upper<<' '<<countbits(hard)<<' '<<upper<<' '<<status<<' '<<b.work<<' '<<c.work<<' '<<attempts;
        if(status==1){
            auto push=[](Mask v){cout<<' '<<U(v)<<' '<<U(v>>64);};
            for(Mask f=p.singles;f;f&=f-1)push(bit(first(f)));
            for(auto g:book)push(g.rows);
        }
        cout<<'\n';
    }
}
