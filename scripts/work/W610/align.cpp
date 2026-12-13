#define W610_PATH_LIBRARY
#include "path.cpp"
using Clock=chrono::steady_clock;
const auto started=Clock::now();
double elapsed(){return chrono::duration<double>(Clock::now()-started).count();}
struct Cap{};
struct Timeout{};
struct Search{
    long long nodes=0;
    int n,m;
    V y,prev;
    Sets x;
    Mask common[83],kept[144];
    vector<uint8_t> costs;
    int lower(int i,int j)const{return costs[(m-i)*(n+1)+n-j];}
    template<bool reverseCheck>
    bool walk(int i,int j,int budget){
        if(++nodes>1000000000LL)throw Cap{};
        if(!(nodes%1048576)&&elapsed()>1200)throw Timeout{};
        if(n-j<=budget)return true;
        if(i==m||lower(i,j)>budget)return false;
        int r=y[j];
        Mask ok=x[i];
        if(reverseCheck){
            for(int t=prev[j];t>=0&&ok;t=prev[t])ok&=kept[t];
        }else ok&=common[r];
        if(ok){
            Mask old=common[r];
            common[r]=ok;kept[j]=x[i];
            if(walk<reverseCheck>(i+1,j+1,budget))return true;
            common[r]=old;
        }
        if(!budget)return false;
        // A substitution may be optimal even on a currently compatible cell.
        kept[j]=~Mask(0);
        if(lower(i+1,j+1)<budget && walk<reverseCheck>(i+1,j+1,budget-1))return true;
        if(lower(i,j+1)<budget && walk<reverseCheck>(i,j+1,budget-1))return true;
        return lower(i+1,j)<budget && walk<reverseCheck>(i+1,j,budget-1);
    }
    bool test(const Sets& src,const V& wire,int b,bool rev){
        n=wire.size();m=src.size();
        x=src;y=wire;
        if(rev){reverse(x.begin(),x.end());reverse(y.begin(),y.end());}
        costs.resize((n+1)*(m+1));
        int minCost=path(Sets(x.rbegin(),x.rend()),V(y.rbegin(),y.rend()),costs.data());
        if(minCost>b)return false;
        fill_n(common,83,~Mask(0));
        V last(83,-1);prev.resize(n);
        for(int j=0;j<n;++j){prev[j]=last[y[j]];last[y[j]]=j;}
        for(int i=0;i<=m;++i)if(lower(i,0)<=b){
            if(rev?walk<true>(i,0,b):walk<false>(i,0,b))return true;
        }
        return false;
    }
};
void controls(){
    Search s;
    mt19937 gen(610);
    // Enumerate all monotone alignments on short masks. Compute the best
    // paid erasures on aligned positions separately for each rank.
    for(int t=0;t<1000;++t){
        Sets x(5);V y(5);
        for(auto& c:x)c=1+gen()%7;
        for(auto& r:y)r=gen()%2;
        int best=5;Sets z(5);
        auto go=[&](auto& self,int i,int j,int skips)->void{
            if(j==5){
                int cost=skips;
                for(int r:{0,1}){
                    int f[3]={},peak=0;
                    for(int k=0;k<5;++k)if(y[k]==r){
                        ++cost;
                        for(int c=0;c<3;++c)if(z[k]>>c&1)peak=max(peak,++f[c]);
                    }
                    cost-=peak;
                }
                best=min(best,cost);return;
            }
            if(i<5){
                z[j]=x[i];self(self,i+1,j+1,skips);
                self(self,i+1,j,skips+1);
            }
            z[j]=0;self(self,i,j+1,skips);
        };
        for(int i=0;i<=5;++i)go(go,i,0,0);
        for(bool rev:{false,true}){
            assert(s.test(x,y,best,rev));
            if(best)assert(!s.test(x,y,best-1,rev));
        }
    }
    for(int n:{97,101,116,100,135,122,117,118,112}){
        V y;Sets x;
        for(int j=0;j<n;++j){y.push_back(j%19);x.push_back(1u<<(j%19));}
        x.erase(x.begin()+12);x.insert(x.begin()+36,1u<<21);
        for(int i:{46,61,83})x[i]=1u<<22;
        for(bool rev:{false,true}){
            assert(s.test(x,y,5,rev));
            assert(!s.test(x,y,4,rev));
        }
    }
}
int main(){
    controls();
    cerr<<"alignment controls passed "<<elapsed()<<"s\n";
    ifstream packets(root+"packets"),books(root+"books");
    vector<Query> queries;
    for(int p=0;p<9;++p){string s; packets>>s;queries.emplace_back(p,s);}
    vector<Sets> src;
    for(int r=0;r<100;++r){
        Book b=readrun(books);Sets s;
        for(auto& l:b)for(auto& w:l)for(int j=0;j<int(w.size());++j)
            s.push_back((1u<<(w[j]-65))|(1u<<(w[w.size()-1-j]-65)));
        src.push_back(s);
    }
    ofstream out("results/work/W610/align.tsv");
    out<<"budget\tlang\tpanel\treverse\tcompleted_runos\tstatus\tnodes\n";
    for(int b:{5,6}){
        bool passed=true;
        for(int h=0;h<2;++h)for(int p=0;p<9;++p){
            int prior=-1;
            for(int rev=0;rev<2;++rev){
                Search check;int status=0,r=0;
                try{
                    for(;r<50;++r){
                        if(elapsed()>1200)throw Timeout{};
                        if(check.test(src[50*h+r],queries[p].y,b,rev)){status=1;++r;break;}
                    }
                }catch(Cap&){status=2;}catch(Timeout&){status=3;}
                out<<b<<'\t'<<h<<'\t'<<p<<'\t'<<rev<<'\t'<<r<<'\t'<<status<<'\t'<<check.nodes<<endl;
                if(status==3)return 0;
                if(status)passed=false;
                if(rev&&status<2&&prior<2)assert(prior==status);
                prior=status;
            }
            cerr<<b<<" "<<h<<" "<<p<<" "<<elapsed()<<"s\n";
        }
        if(!passed)break;
    }
}
