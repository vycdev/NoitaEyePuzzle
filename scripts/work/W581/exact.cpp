#define JOINT_LIB
#include "joint.cpp"
int main(){
    Book b(0),sh(1);test();
    vector<Masks> m;
    for(int r=0;r<50;r++)m.push_back(possible(b.runs[r][0],b.lengths[r]));
    for(auto &x:eyes()){
        int k=x.size(),surv=0,matches=0;
        auto g=group(x);
        for(int r=0;r<50;r++){
            auto &a=m[r];
            for(int p=0;p+k<=int(a.size());p++){
                bool ok=true;
                for(auto &s:g){
                    Mask u=~0u;
                    for(int j:s)u&=a[p+j];
                    if(!u){ok=false;break;}
                }
                if(!ok)continue;
                surv++;
                auto l=build(b,r,p,k,g);
                Dual d(g,l,a.data()+p);
                bool feasible=d.feasible(0);
                order(l);
                assert((search(g,l,0,a.data()+p,1)==0)==feasible);
                cout<<"candidate "<<k<<" "<<r+1<<" "<<p<<" "<<feasible<<endl;
                matches+=feasible;
            }
        }
        // Plant a real shuffled line order, with up to 5 occurrences per class.
        for(int r=0;r<24;r++){
            int p=r%2?0:m[r].size()-k;
            V y;
            int counts[32]={};
            for(int j=0;j<k;j++){
                B v=sh.runs[r][0][p+j]%32;
                if(counts[v]<5){y.push_back(v);counts[v]++;}
                else y.push_back(32);
            }
            auto groups=group(y);
            groups.erase(remove_if(groups.begin(),groups.end(),[&](auto &s){return y[s[0]]==32;}),groups.end());
            auto l=build(b,r,p,k,groups);
            Dual dual(groups,l,m[r].data()+p);
            assert(dual.feasible(0));
            order(l);assert(search(groups,l,0,m[r].data()+p,1)==0);
        }
        cout<<"panel "<<k<<" "<<surv<<" "<<matches<<" 24"<<endl;
    }
    cout<<"seconds "<<elapsed()<<endl;
}
