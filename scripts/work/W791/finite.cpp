#define W791_EXTRA_LIBRARY
#include "extra.cpp"
#include <random>
// A directly simulated bank oracle for short decks. Construct the eligible
// instructions from the full physical sequence, without Local's tables.
using Tiny=vector<int>;
using Tape=vector<pair<int,int>>;
Tiny play(Tiny d,const Tape &log,int skip){
    for(auto [i,j]:log) if(i!=skip) swap(d[i],d[j]);
    return d;
}
bool actual(int n,const Tape &log,const Packet &p,int limit){
    vector<vector<int>> eligible(n,{0});
    Tiny id(n);
    for(int j=0;j<n;j++) id[j]=j;
    Tiny full=play(id,log,0);
    for(auto [i,j]:log) if(i!=j){
        auto skip=play(id,log,i);
        for(int r=0;r<n;r++){
            bool slot=r==i || r==j;
            bool start=find(skip.begin(),skip.end(),r)-skip.begin()!=find(full.begin(),full.end(),r)-full.begin();
            bool end=skip[r]!=full[r];
            if(slot||start||end) eligible[r].push_back(i);
        }
    }
    for(int bank=1;bank<(1<<n);bank++) if(__builtin_popcount(bank)==limit){
        bool works=true;
        for(auto &row:p.w){
            set<Tiny> states{Tiny(p.d.begin(),p.d.begin()+n)};
            for(int g:row){
                set<Tiny> after;
                for(auto &d:states){
                    int r=find(d.begin(),d.end(),g)-d.begin();
                    if(bank&(1<<r)) for(int k:eligible[r]) after.insert(play(d,log,k));
                }
                states.swap(after);
                if(states.empty()){works=false;break;}
            }
            if(!works) break;
        }
        if(works) return true;
    }
    return false;
}
int main(){
    mt19937 rng(791);
    int branched=0;
    for(int n:{4,5}){
        if(n==5 && branched) break;
        int nlog=n==4?24:120;
        for(int len:{2,6}){
            int cases=0,pos=0,neg=0,fp=0,split=0,depart=0,nontrivial=0;
            for(int id=0;id<nlog;id++) for(int rev:{0,1}){
                Tape log;
                int a=id;
                for(int i=n-1;i>0;i--){log.emplace_back(i,a%(i+1));a/=i+1;}
                Packet p{};
                for(int i=0;i<N;i++) p.d[i]=i;
                for(auto [i,j]:log) swap(p.d[i],p.d[j]);
                for(int i=0;i<N;i++) p.where[p.d[i]]=i;
                if(rev) reverse(log.begin(),log.end());
                Tape padded=log;
                for(int i=n;i<N;i++) padded.emplace_back(i,i);
                Local m(padded);
                int words=(len==2?n*n*n*n:100);
                for(int word=0;word<words;word++){
                    int z=word;
                    p.w.assign(2,Tiny(len));
                    for(auto &row:p.w) for(int &g:row){
                        g=len==2?z%n:rng()%n;
                        z/=n;
                    }
                    for(int limit=1;limit<n;limit++){
                        Extra e(m,p,0);
                        e.limit=limit;e.clocks=len;e.panels=2;
                        int ret=e.visit(0,ALL^(bit(n)-1));
                        bool truth=actual(n,log,p,limit);
                        assert(ret!=2 && (!truth || ret==1));
                        if(!ret) assert(e.dead==e.splits+1);
                        cases++;pos+=truth;neg+=!ret;fp+=ret&&!truth;
                        split+=e.splits;depart+=e.extra;nontrivial+=e.additional;
                    }
                }
            }
            branched+=nontrivial;
            cout<<n<<" "<<len<<" "<<cases<<" "<<pos<<" "<<neg<<" "<<fp<<" "<<split<<" "<<depart
                <<" "<<nontrivial<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
        }
    }
    assert(branched);
}
