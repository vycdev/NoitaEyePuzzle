#define GROUPS
#include "independent.cpp"
#include <map>
#include <set>
#include <string>
using namespace std;
unordered_set<M> candidates,valid[28];
bool supports(int p,M bank){
    if(cover[p].count(bank))return true;
    for(M v:choices[p]){
        if(pc(v)>=pc(bank))break;
        if((v&bank)==v)return true;
    }
    return false;
}
void expand(M z,int begin){
    if(pc(z)==27){
        candidates.insert(z);
        if(candidates.size()>limit){cout<<"CAP"<<endl;exit(2);}
    }else{
        for(int i=begin;i<=42-(27-pc(z));i++){
            int d=rev?41-i:i;
            if(!(z&bit(d)))expand(z|bit(d),i+1);
        }
    }
}
struct Part{M mask=0;vector<M> gaps;};
Part constraints(int p,int root){
    int end[192],s=root,t=0;
    vector<int> piles[2];
    Part v;
    for(auto &e:events[p]){
        int a=e.before,g=packet[p][t],b=0,f=0,k=0;
        int q=tab[2*s+(a>=0)];
        if(!rev){
            for(int j:e.intervening)b+=end[j];
            f=int(e.intervening.size())-b;
            if(a>=0)k=end[a]?b:f;
        }else{
            if(a<0){f=piles[0].size();b=piles[1].size();}
            else{
                auto &pile=piles[end[a]];
                auto it=find(pile.begin(),pile.end(),g);
                k=it-pile.begin();pile.erase(it);
            }
            piles[q/3].insert(piles[q/3].begin(),g);
        }
        if(a>=0)v.mask|=bit(min(k,82-k));
        else v.gaps.push_back(bit(1+min({41,82-b,82-f}))-bit(min(f,b)));
        end[t++]=q/3;s=q%3;
    }
    return v;
}
// Per feasible bank keep one representative per panel subset covered.
struct Cover{int code;array<int,9> roots;};
map<M,map<int,Cover>> hits;
bool fits(Part &v,M bank){
    if((bank&v.mask)!=v.mask)return false;
    for(auto x:v.gaps)if(!(x&bank))return false;
    return true;
}
void score(){
    for(int code=0;code<46656;code++){
        int z=rev?46655-code:code;
        for(int k=0;k<6;k++){tab[k]=z%6;z/=6;}
        Part parts[9][3];
        for(int p=0;p<9;p++)for(int s=0;s<3;s++)parts[p][s]=constraints(p,s);
        for(auto &[bank,records]:hits){
            int mask=0;Cover c{rev?46655-code:code,{}};
            for(int p=0;p<9;p++)for(int s=0;s<3;s++)if(fits(parts[p][s],bank)){
                mask|=1<<p;c.roots[p]=s;break;
            }
            if(mask)records.emplace(mask,c);
        }
    }
    for(auto &[bank,reps]:hits){
        cout<<"B "<<bank;
        for(auto &[mask,c]:reps){
            int k=0;
            for(int p=8;p>=0;p--)k=k*3+c.roots[p];
            cout<<" "<<mask<<" "<<c.code<<" "<<k;
        }
        cout<<endl;
    }
}
int main(int argc,char **argv){
    prepare(argc,argv);
    assert(m==3 && cap==27);
    if(argc>4){
        M b=stoull(argv[4]);
        for(int p=0;p<9;p++)assert(supports(p,b));
        hits[b];score();
        return 0;
    }
    unordered_set<M> pairs;
    for(M a:choices[order[0]])for(M b:choices[order[1]])if(pc(a|b)<=27)
        pairs.insert(a|b);
    for(M z:pairs)expand(z,0);
    cout<<"D "<<pairs.size()<<" "<<candidates.size()<<endl;
    for(M z:candidates){
        bool ok=true;
        for(int i=2;i<9;i++)if(!supports(order[i],z)){ok=false;break;}
        if(ok)valid[27].insert(z);
    }
    for(int k=27;k>=1 && !valid[k].empty();k--){
        cout<<"L "<<k<<" "<<valid[k].size()<<endl;
        for(M bank:valid[k]){
            hits[bank];
            for(M b=bank;b;b&=b-1){
                M z=bank^(b&-b);
                bool ok=true;
                for(int p:order)if(!supports(p,z)){ok=false;break;}
                if(ok)valid[k-1].insert(z);
            }
        }
        assert(valid[k-1].size()<=limit);
    }
    score();
}
