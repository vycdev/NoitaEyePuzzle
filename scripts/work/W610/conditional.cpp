#define W610_PATH_LIBRARY
#include "path.cpp"
using Clock=chrono::steady_clock;
const auto started=Clock::now();
double elapsed(){return chrono::duration<double>(Clock::now()-started).count();}
struct Cap{};
struct Timeout{};
double elapsed_limit=1650;
struct Conditional{
    long long nodes=0,reject=0;
    int m,n;
    V ranks;
    Sets masks,band[7];
    vector<uint8_t> costs;
    vector<pair<int,int>> crossing[144];
    Mask domain[83],old[144];
    int lower(int i,int j)const{return costs[(m-i)*(n+1)+n-j];}
    bool possible(int i,int j,int b)const{
        auto &c=crossing[j];
        // u is the allowed number of payload erasures. For d=b-u
        // source-only steps, every retained offset is in [-u,d].
        const Mask* q=band[b].data()+6+i;
        for(int u=b;u>=0;--u){
            int rest=u;
            for(auto [k,r]:c)
                if(!(domain[r]&q[k-u])&&--rest<0)break;
            if(rest>=0)return true;
        }
        return false;
    }
    // Enumerate the length of the clean stretch up to the next edit.
    // Success needs only a nonempty intersection, never a choice of letter.
    bool extend(int i,int j,int b,int lastGap){
        if(++nodes>2000000000LL)throw Cap{};
        if(!(nodes%1048576)&&elapsed()>elapsed_limit)throw Timeout{};
        if(n-j<=b)return true;
        if(b&&b<=4&&!possible(i,j,b)){++reject;return false;}
        int first=j;
        while(i<m&&j<n){
            if(b){
                if(lower(i+1,j+1)<b&&extend(i+1,j+1,b-1,0))return true;
                if(lastGap!=1&&lower(i,j+1)<b&&extend(i,j+1,b-1,-1))return true;
                if(lastGap!=-1&&lower(i+1,j)<b&&extend(i+1,j,b-1,1))return true;
            }
            int r=ranks[j];
            if(!(domain[r]&masks[i]))break;
            old[j]=domain[r];domain[r]&=masks[i];
            ++i;++j;lastGap=0;
            if(n-j<=b)return true;
            if(lower(i,j)>b)break;
        }
        while(j>first){--j;domain[ranks[j]]=old[j];}
        return false;
    }
    bool test(const Sets& x,const V& y,int b,bool rev){
        n=y.size();m=x.size();
        masks=x;ranks=y;
        if(rev){reverse(ranks.begin(),ranks.end());reverse(masks.begin(),masks.end());}
        costs.resize((n+1)*(m+1));
        if(path(Sets(masks.rbegin(),masks.rend()),V(ranks.rbegin(),ranks.rend()),costs.data())>b)return false;
        for(int k=1;k<=min(4,b);++k){
            band[k].assign(m+160,0);
            for(int t=0;t<m;++t)for(int z=0;z<=k;++z)
                band[k][6+t-z]|=masks[t];
        }
        bool used[83]={};
        for(int j=0;j<n;++j){
            crossing[j].clear();
            for(int t=n-1;t>=j;--t)if(used[ranks[t]])
                crossing[j].emplace_back(t-j,ranks[t]);
            used[ranks[j]]=true;
        }
        fill_n(domain,83,~Mask(0));
        for(int i=0;i<=m;++i)
            if(lower(i,0)<=b&&extend(i,0,b,0))return true;
        return false;
    }
};
void controls(){
    Conditional s;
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
#ifndef W610_PARTIAL
int main(){
    controls();
    cerr<<"conditional controls passed "<<elapsed()<<"s\n";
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
    bool need[2][9]={};
    bool complete[2][9][2]={};
    ifstream priorRows("results/work/W610/align.tsv");
    string header;getline(priorRows,header);
    int radius,h0,p0,rev0,done,status0;long long calls;
    while(priorRows>>radius>>h0>>p0>>rev0>>done>>status0>>calls)if(radius==5){
        assert(status0!=1);
        complete[h0][p0][rev0]=status0==0&&done==50;
    }
    for(int h=0;h<2;++h)for(int p=0;p<9;++p)
        need[h][p]=!(complete[h][p][0]&&complete[h][p][1]);
    ofstream out("results/work/W610/conditional.tsv");
    out<<"budget\tlang\tpanel\treverse\tcompleted_runos\tstatus\tnodes\tpruned\n";
    for(int b:{5,6}){
        bool passed=true;
        for(int h=0;h<2;++h)for(int p=0;p<9;++p){
            if(b==5&&!need[h][p])continue;
            int prior=-1;
            for(int rev=0;rev<2;++rev){
                Conditional check;int status=0,r=0;
                try{
                    for(;r<50;++r){
                        if(elapsed()>elapsed_limit)throw Timeout{};
                        if(check.test(src[50*h+r],queries[p].y,b,rev)){status=1;++r;break;}
                    }
                }catch(Cap&){status=2;}catch(Timeout&){status=3;}
                out<<b<<'\t'<<h<<'\t'<<p<<'\t'<<rev<<'\t'<<r<<'\t'<<status<<'\t'<<check.nodes<<'\t'<<check.reject<<endl;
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

#endif
