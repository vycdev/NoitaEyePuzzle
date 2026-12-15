#include "tight.hpp"
#include "joint.hpp"

int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Case a;
    int rows,mmax,trials;
    U limit;
    while(cin>>rows>>mmax>>limit>>trials && read(a)){
        Instance p(a,false),r(a,true);
        Budget b{0,limit},c{0,limit};
        int upper=-1,status=-1,attempts=0,nr=-1;
        Book book;
        try{
            Clique{b,false}.tighten(p);
            Clique{c,true}.tighten(r);
            assert(p.graphs==r.graphs && p.maxsize==r.maxsize);
            Mask hard=p.subset(rows,mmax);
            nr=countbits(hard);
            if(p.k<0 || p.k*p.upper<countbits(p.active)){status=0;}
            else if(p.k==0){status=1;}
            else{
                Maximum first(p,b,false),second(r,c,true);
                int u=first.dp(hard,p.k);
                if(u<countbits(p.active)){
                    assert(second.dp(hard,r.k)==u);
                    status=0;
                }
                upper=u;
                if(status<0){
                    Joint fill(p,first,hard);
                    book=fill.generate(trials,attempts);
                    if(!book.empty())status=1;
                }
            }
        }catch(Limit&){}
        cout<<p.forced<<' '<<p.upper<<' '<<nr<<' '<<upper<<' '<<status<<' '<<b.work<<' '<<c.work<<' '<<attempts;
        if(status==1){
            auto push=[](Mask v){cout<<' '<<U(v)<<' '<<U(v>>64);};
            for(Mask f=p.singles;f;f&=f-1)push(bit(first(f)));
            for(auto g:book)push(g.rows);
        }
        cout<<'\n';
    }
}
