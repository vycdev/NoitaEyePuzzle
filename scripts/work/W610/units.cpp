#define W610_DISTANCE_LIBRARY
#include "distance.cpp"
using Edges=vector<U>;
int sizebits(U m){return __builtin_popcountll(m);}
U one(U x){return x&-x;}
// Each incompatible pair and each pairwise-compatible incompatible triple
// must lose a unit. An empty intersection has a witness of this size:
// take a first set and at most one other set excluding each of its letters.
void edges(Edges& e,const Mask* s,const int* u,const Groups& groups){
    e.clear();
    auto bit=[&](int i){return U(1)<<(u[i]-u[0]);};
    for(auto &v:groups){
        int n=v.size();
        for(int a=0;a<n;++a)for(int b=0;b<a;++b){
            int i=v[a],j=v[b];
            Mask m=s[i]&s[j];
            if(!m)e.push_back(bit(i)|bit(j));
            else for(int c=0;c<b;++c){
                int k=v[c];
                if(!(m&s[k])&&(s[i]&s[k])&&(s[j]&s[k]))
                    e.push_back(bit(i)|bit(j)|bit(k));
            }
        }
    }
}
bool valid(const Mask* s,const int* u,const Groups& groups,U removed){
    for(auto &v:groups){
        Mask common=~0u;
        for(int j:v)if(!(removed>>(u[j]-u[0])&1))common&=s[j];
        if(!common)return false;
    }
    return true;
}
// Search A branches on all vertices in a shortest remaining edge.
bool hit(const Edges& e,U chosen,int budget,U& result){
    U pick=0,used=0;
    int len=4,lower=0;
    for(U edge:e)if(!(chosen&edge)){
        if(!(used&edge)){
            used|=edge;
            if(++lower>budget)return false;
        }
        int k=sizebits(edge);
        if(k<len){pick=edge;len=k;}
    }
    if(!pick){result=chosen;return true;}
    for(;pick;pick&=pick-1)
        if(hit(e,chosen|one(pick),budget-1,result))return true;
    return false;
}
// Search B includes or forbids a high-incidence unit. Propagate choices
// forced by forbidden units. Reverse edge order for the packing bound.
bool second(const Edges& e,U excluded,int b){
    int count[64]={};
    U packed=0;
    int best=0,degree=0,lower=0;
    for(auto p=e.rbegin();p!=e.rend();++p){
        U v=*p&~excluded;
        if(!v)return false;
        if(!(packed&v)){
            packed|=v;if(++lower>b)return false;
        }
        for(;v;v&=v-1){
            int j=__builtin_ctzll(v);
            if(++count[j]>degree){best=j;degree=count[j];}
        }
    }
    if(!degree)return true;
    U x=U(1)<<best;
    Edges next;next.reserve(e.size());
    for(U a:e)if(!(a&x))next.push_back(a);
    return second(next,excluded,b-1)||second(e,excluded|x,b);
}
void tiny(){
    mt19937 gen(610);
    for(int t=0;t<10000;++t){
        V y,u;Sets x;
        for(int j=0;j<12;++j){
            y.push_back(gen()%4);
            x.push_back((1u<<(gen()%6))|(1u<<(gen()%6)));
            u.push_back(j?min(7,u.back()+int(gen()%2)):0);
        }
        auto g=groups(y);Edges e;
        edges(e,x.data(),u.data(),g);
        int k=99;U witness=0;
        for(U mask=0;mask<(1u<<(u.back()+1));++mask){
            bool ok=valid(x.data(),u.data(),g,mask);
            assert(ok==all_of(e.begin(),e.end(),[&](U a){return a&mask;}));
            if(ok)k=min(k,sizebits(mask));
        }
        assert(hit(e,0,k,witness)&&second(e,0,k));
        if(k)assert(!hit(e,0,k-1,witness)&&!second(e,0,k-1));
    }
}
struct BestUnit{int n=64,r=-1,a=-1;U lost=0;};
int main(){
    auto start=chrono::steady_clock::now();
    tiny();
    ifstream packets(root+"packets"),books(root+"books");
    vector<Query> queries;
    for(int p=0;p<9;++p){string s; packets>>s;queries.emplace_back(p,s);}
    ofstream out("results/work/W610/units.tsv");
    out<<"lang\tunit\tpanel\tmin\truno\tstart\terased_mask\n";
    for(int h=0;h<2;++h){
        vector<Book> runs;
        for(int i=0;i<50;++i)runs.push_back(readrun(books));
        for(int unit=0;unit<2;++unit){
            BestUnit best[9];Edges e;
            long windows=0;
            for(int r=0;r<50;++r){
                V u;Sets s;
                int line=0,word=0;
                for(auto &l:runs[r]){
                    for(auto &w:l){
                        for(int i=0;i<int(w.size());++i){
                            u.push_back(unit?line:word);
                            s.push_back((1u<<(w[i]-65))|(1u<<(w[w.size()-1-i]-65)));
                        }
                        ++word;
                    }
                    ++line;
                }
                for(int p=0;p<9;++p){
                    auto &y=queries[p].y;auto g=groups(y);
                    int n=y.size();
                    auto &v=best[p];
                    for(int a=0;a+n<=int(s.size());++a){
                        ++windows;
                        assert(u[a+n-1]-u[a]<64);
                        edges(e,&s[a],&u[a],g);
                        U z=0;
                        while(v.n>0&&hit(e,0,v.n-1,z)){
                            assert(valid(&s[a],&u[a],g,z));
                            v={sizebits(z),r+1,a,z};
                        }
                        assert(v.n>0&&!second(e,0,v.n-1));
                    }
                }
            }
            int sum=0;
            for(int p=0;p<9;++p){
                auto v=best[p];sum+=v.n;
                out<<h<<'\t'<<unit<<'\t'<<p<<'\t'<<v.n<<'\t'<<v.r<<'\t'<<v.a<<'\t'<<v.lost<<'\n';
            }
            out.flush();
            cerr<<"units "<<h<<" "<<unit<<" "<<windows<<" "<<sum<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"s\n";
        }
    }
}
