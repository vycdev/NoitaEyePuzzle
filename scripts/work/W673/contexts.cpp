#include "lattice.h"
#include <numeric>
#include <random>
#include <set>
using namespace std;

using Deck=array<int,83>;
struct Panel{int k; Word v,prev;};
Deck rankof[3];
I total=0;
bool distinct(Word w){
    sort(w.begin(),w.end());
    return adjacent_find(w.begin(),w.end())==w.end();
}

// Convert to inverse indices. For refill, extra draws belong immediately
// before the accepted item of the same message. Repeated positions are legal.
Word indices(const Word& v,const Word& prev,int mode){
    Word out;
    for(int i=0;i<9;i++){
        int x=v[i],b=prev[i];
        assert(x!=b);
        if(mode==0)out[i]=x;
        if(mode==1)out[i]=x-(x>b);
        if(mode==2)out[i]=x==82?b:x;
        if(mode==3)out[i]=(x+82-b)%83;
    }
    return out;
}
template<class Emit>void redraw(const Word& v,const Word& prev,int u,int w,int law,Emit emit){
    int raw[11],n=0;
    for(int i=0;i<9;i++){
        if(u==i)raw[n++]=prev[i];
        if(w==i)raw[n++]=prev[i];
        raw[n++]=v[i];
    }
    Word prefix;
    copy(raw,raw+9,prefix.begin());
    test(prefix,law,0,82,false,[&](I seed){
        I s=seed;
        for(int i=0;i<n;i++){
            s=s*a%p;
            if(draw(law,s,83)!=raw[i])return;
        }
        emit(seed);
    });
}
int plants(){
    mt19937 gen(67309);
    int ok=0;
    for(int law=0;law<2;law++)for(int i=0;i<1000;i++){
        I seed=1+gen()%(p-1);
        I s=seed;
        Word prev,v;
        int skip=i%9;
        // Force one missed draw at a known position in independently
        // emitted data. Discard plants that incur an additional rejection.
        bool good=true;
        for(int z=0;z<9;z++){
            s=s*a%p;
            int x=draw(law,s,83);
            if(z==skip){
                prev[z]=x;
                s=s*a%p;
                v[z]=draw(law,s,83);
                if(v[z]==x)good=false;
            }else{
                prev[z]=(x+1+gen()%82)%83;
                v[z]=x;
            }
        }
        if(!good)continue;
        int count=0;
        redraw(v,prev,skip,-1,law,[&](I x){count+=x==seed;});
        assert(count==1);ok++;
        for(int mode=1;mode<=3;mode++){
            Word idx=indices(v,prev,mode);
            for(int j=0;j<9;j++){
                Deck d;
                iota(d.begin(),d.end(),0);
                if(mode==2)swap(d[prev[j]],d.back());
                if(mode==3)rotate(d.begin(),d.begin()+prev[j]+1,d.end());
                if(mode==1)rotate(d.begin()+prev[j],d.begin()+prev[j]+1,d.end());
                assert(d[idx[j]]==v[j] && idx[j]<82);
            }
        }
    }
    return ok;
}
int main(){
    load();init();
    cout<<"plants "<<plants()<<"\n";
    for(auto &d:rankof)for(int &x:d)cin>>x;
    int rows;cin>>rows;
    vector<Panel> panels(rows);
    for(auto &r:panels){
        cin>>r.k;
        for(auto& x:r.v)cin>>x;
        for(auto& x:r.prev)cin>>x;
    }
    int trial;
    while(cin>>trial){
        Word order;for(auto& x:order)cin>>x;
        for(const auto& r:panels)for(int deck=0;deck<3;deck++)for(int rev=0;rev<2;rev++){
            Word v,prev;
            for(int j=0;j<9;j++){
                int m=order[rev?8-j:j];
                v[j]=rankof[deck][r.v[m]];
                prev[j]=rankof[deck][r.prev[m]];
            }
            auto emit=[&](I seed,int mode,int law,int deal,int u,int w){
                cout<<"match "<<trial<<" "<<r.k<<" "<<deck<<" "<<rev<<" "<<mode<<" "<<law<<" "<<deal<<" "<<u<<" "<<w<<" "<<seed<<"\n";
            };
            for(int mode=(deck==0);mode<=3;mode++){
                Word ix=indices(v,prev,mode);
                int maxdeal=distinct(ix);
                for(int law=0;law<2;law++)for(int d=0;d<=maxdeal;d++){
                    ++total;
                    test(ix,law,0,mode?81:82,d,[&](I seed){emit(seed,mode,law,d,-1,-1);});
                }
            }
            for(int u=0;u<9;u++)for(int w=-1;w<=u;w++)for(int law=0;law<2;law++){
                ++total;
                redraw(v,prev,u,w,law,[&](I seed){emit(seed,4,law,0,u,w);});
            }
        }
    }
    cout<<"total "<<total<<"\n";
}
