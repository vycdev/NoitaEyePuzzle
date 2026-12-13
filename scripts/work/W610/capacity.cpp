#define W610_DISTANCE_LIBRARY
#include "distance.cpp"
using Domain=array<Mask,83>;
long checks=0;
struct Word{
    string s;
    Mask set=0;int copies[32]={};
    explicit Word(string w):s(w){
        for(char c:s){set|=1u<<(c-65);++copies[c-65];}
    }
};
struct Part{
    const Word* w;
    V ranks;
    // Distinct positions of the same rank may split in this relaxation.
    bool match(const Domain& d)const{
        int owner[64];fill_n(owner,w->s.size(),-1);
        auto augment=[&](auto &self,int r,U& visited)->bool{
            for(int j=0;j<int(w->s.size());++j){
                if((visited>>j&1)||!(d[r]>>(w->s[j]-65)&1))continue;
                visited|=U(1)<<j;
                if(owner[j]<0||self(self,owner[j],visited)){
                    owner[j]=r;return true;
                }
            }
            return false;
        };
        for(int r:ranks){
            U visited=0;
            if(!augment(augment,r,visited))return false;
        }
        return true;
    }
    bool hall(const Domain& d)const{
        // For each subset of distinct domains include all equivalent positions.
        // This maximizes demand without enlarging the union.
        map<Mask,int> table;
        for(int r:ranks)++table[d[r]];
        vector<pair<Mask,int>> a(table.begin(),table.end());
        auto walk=[&](auto &self,int j,Mask allowed,int demand)->bool{
            if(j==int(a.size())){
                int stock=0;
                for(;allowed;allowed&=allowed-1)stock+=w->copies[__builtin_ctz(allowed)];
                return stock>=demand;
            }
            return self(self,j+1,allowed|a[j].first,demand+a[j].second)
                && self(self,j+1,allowed,demand);
        };
        return walk(walk,0,0,0);
    }
    bool test(const Domain& d)const{
        ++checks;
        assert(w->s.size()<64);
        bool ok=match(d);
        assert(ok==hall(d));
        return ok;
    }
};
struct Source{
    vector<Word> words;
    V pos;
    Sets masks;
    explicit Source(const Book& b){
        for(auto& line:b)for(auto &w:line){
            words.emplace_back(w);
            for(size_t i=0;i<w.size();++i){
                pos.push_back(words.size()-1);
                masks.push_back(words.back().set);
            }
        }
    }
    int screen(int a,const V& y,const Groups& g)const{
        for(auto &v:g){
            Mask shared=~Mask(0);
            for(int j:v)shared&=masks[a+j];
            if(!shared)return 0;
        }
        Domain d;d.fill(~Mask(0));
        V times(83);
        for(int r:y)++times[r];
        vector<Part> parts;
        for(int i=0;i<int(y.size());){
            auto &w=words[pos[a+i]];
            Part p{&w,{}};
            int multiplicity[83]={};
            do{
                int r=y[i++];
                if(times[r]>1){
                    ++multiplicity[r];
                    p.ranks.push_back(r);
                }
            }while(i<int(y.size())&&pos[a+i]==pos[a+i-1]);
            for(int r:p.ranks){
                Mask allowed=0;
                for(int c=0;c<32;++c)if(w.copies[c]>=multiplicity[r])allowed|=1u<<c;
                d[r]&=allowed;
                if(!d[r])return 1;
            }
            if(p.ranks.size()>1)parts.push_back(p);
        }
        for(auto &p:parts)if(!p.test(d))return 2;
        bool changed;
        do{
            changed=false;
            for(auto &p:parts){
                if(!p.test(d))return 3;
                for(int r:p.ranks){
                    if(__builtin_popcount(d[r])==1)continue;
                    Mask keep=0,all=d[r];
                    for(Mask u=all;u;u&=u-1){
                        d[r]=u&-u;
                        if(p.test(d))keep|=d[r];
                    }
                    if(!keep)return 3;
                    d[r]=keep;changed|=keep!=all;
                }
            }
        }while(changed);
        return 4;
    }
};
int main(){
    auto start=chrono::steady_clock::now();
    ifstream packets(root+"packets"),books(root+"books");
    vector<Query> queries;
    for(int p=0;p<9;++p){string s; packets>>s;queries.emplace_back(p,s);}
    ofstream out("results/work/W610/capacity.tsv");
    out<<"lang\tpanel\tbag\tstock\tmatching\tpropagated\n";
    mt19937 gen(610);
    for(int h=0;h<2;++h){
        int count[9][5]={};
        for(int r=0;r<50;++r){
            Book b=readrun(books);
            Source src(b);
            V symbols;
            for(auto &w:src.words){
                string s=w.s;shuffle(s.begin(),s.end(),gen);
                for(char c:s){
                    int y=c-65+32*(gen()%2);
                    if(!symbols.empty()&&symbols.back()==y)y^=32;
                    symbols.push_back(y);
                }
            }
            for(int p=0;p<9;++p){
                auto &y=queries[p].y;
                auto g=groups(y);
                int n=symbols.size()-y.size()+1;
                int a=gen()%n;
                V z(symbols.begin()+a,symbols.begin()+a+y.size());
                assert(src.screen(a,z,groups(z))==4);
                for(a=0;a<n;++a)++count[p][src.screen(a,y,g)];
            }
        }
        for(int p=0;p<9;++p){
            out<<h<<'\t'<<p;
            for(int i=3;i>0;--i)count[p][i]+=count[p][i+1];
            for(int i=1;i<=4;++i)out<<'\t'<<count[p][i];
            out<<'\n';
        }
        cerr<<"capacity "<<h<<" "<<checks<<" matching checks "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"s\n";
    }
}
