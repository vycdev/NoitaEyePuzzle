#define W610_PATH_LIBRARY
#include "path.cpp"
using Clock=chrono::steady_clock;
const auto started=Clock::now();
double elapsed(){return chrono::duration<double>(Clock::now()-started).count();}
struct Timeout{};
double elapsed_limit=1650;
struct Memo {
    int m,n;
    long long calls=0,fresh=0,pruned=0;
    V y,back;
    Sets x;
    Mask held[144];
    vector<uint8_t> lower,memo;
    // Both tables use reversed coordinates. One byte records computed
    // negative bounds in the low nibble and positive ones in the high.
    int idx(int i,int j)const{return (m-i)*(n+1)+(n-j);}
    bool independent(int i,int j,int b){
        if(n-j<=b)return true;
        int cell=idx(i,j);
        uint8_t price=lower[cell];
        if(price>b)return false;
        if(!price)return true;
        auto& byte=memo[cell];
        if((byte&15)>b)return false;
        if((byte>>4)<=b)return true;
        ++fresh;
        bool possible=visit(i,j,b,j);
        if(possible)byte=(b<<4)|(byte&15);
        else byte=(byte&240)|(b+1);
        return possible;
    }
    bool visit(int i,int j,int b,int origin){
        if(!(++calls%1048576)&&elapsed()>elapsed_limit)throw Timeout{};
        // A fresh suffix check only writes scratch entries at or after j.
        // Earlier positions remain available to the full recursive check.
        while(n-j>b){
            if(i==m||lower[idx(i,j)]>b)return false;
            if(b){
                held[j]=~Mask(0);
                if(independent(i+1,j+1,b-1)){
                    if(j==origin||visit(i+1,j+1,b-1,origin))return true;
                }else ++pruned;
                if(independent(i,j+1,b-1)){
                    if(j==origin||visit(i,j+1,b-1,origin))return true;
                }else ++pruned;
                if(independent(i+1,j,b-1)){
                    if(j==origin||visit(i+1,j,b-1,origin))return true;
                }else ++pruned;
            }
            Mask next=x[i];
            for(int t=back[j];t>=origin&&next;t=back[t])next&=held[t];
            if(!next)return false;
            held[j]=x[i];++i;++j;
        }
        return true;
    }
    bool test(const Sets& s,const V& ranks,int budget,bool rev){
        n=ranks.size();m=s.size();y=ranks;x=s;
        if(rev){reverse(x.begin(),x.end());reverse(y.begin(),y.end());}
        lower.resize((m+1)*(n+1));
        if(path(Sets(x.rbegin(),x.rend()),V(y.rbegin(),y.rend()),lower.data())>budget)return false;
        memo.assign(lower.size(),240);
        V last(83,-1);back.resize(n);
        for(int j=0;j<n;++j){back[j]=last[y[j]];last[y[j]]=j;}
        for(int i=0;i<=m;++i)
            if(independent(i,0,budget))return true;
        return false;
    }
};
void controls(){
    Memo s;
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
    cerr<<"memo controls passed "<<elapsed()<<"s\n";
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
    ofstream out("results/work/W610/memo.tsv");
    out<<"lang\tpanel\treverse\tcompleted_runos\tstatus\tcalls\tfresh\tpruned"<<endl;
    for(int p:{0,3})for(int h:{1,0}){
        int previous=-1;
        for(int rev=0;rev<2;++rev){
            Memo z;int status=0,r=0;
            try{
                for(;r<50;++r){
                    if(elapsed()>elapsed_limit)throw Timeout{};
                    if(z.test(src[50*h+r],queries[p].y,6,rev)){status=1;++r;break;}
                    if(r%10==9)cerr<<h<<" "<<p<<" "<<rev<<" "<<r+1<<" "<<elapsed()<<"s\n";
                }
            }catch(Timeout&){status=3;}
            out<<h<<'\t'<<p<<'\t'<<rev<<'\t'<<r<<'\t'<<status<<'\t'<<z.calls<<'\t'<<z.fresh<<'\t'<<z.pruned<<endl;
            if(status==3)return 0;
            if(rev)assert(previous==status);
            previous=status;
        }
    }
}

#endif
