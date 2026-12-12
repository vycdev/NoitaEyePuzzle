// Two exact containment checks on the independent-translation relaxation.
// Budgeting over three windows, never extracting a shift assignment.
#include <iostream>
#include <vector>
#include <array>
#include <cassert>
#include <string>
#include <algorithm>
#include <chrono>
using namespace std;
using Clock=chrono::steady_clock;
using Bits=unsigned __int128;
int link_mode=0;
const Bits ALL=(Bits(1)<<83)-1;
struct Rule {
    string key,mode,letters;
    int sign,m,number;
    bool fixed;
    Rule(string k,int s,string b):key(k),mode(b),sign(s),m(k.size()),fixed(b=="C" || link_mode==2){
        letters=k;
        sort(letters.begin(),letters.end());
        letters.erase(unique(letters.begin(),letters.end()),letters.end());
        number=fixed?1:int(letters.size())*(s==1 && !link_mode?2:1);
        assert(number<=16);
    }
    int group(int t)const{
        if(fixed)return 0;
        return letters.find(key[t%m])+(sign==1 && !link_mode?(t/m)%2*letters.size():0);
    }
};
using Mask=array<Bits,4>;
struct Feasible {
    array<Mask,16> x;
    Feasible(){
        for(auto& row:x)row.fill(ALL);
    }
    void add(int i,int rank,Bits alphabet,bool fixed,bool invert=false){
        Bits allowed=((alphabet>>rank)|(alphabet<<(83-rank)))&ALL;
        if(invert){
            Bits reflected=allowed&1;
            for(int j=1;j<83;j++)if((allowed>>j)&1)reflected|=Bits(1)<<(83-j);
            allowed=reflected;
        }
        if(fixed)allowed=(allowed&1)?ALL:0;
        for(int j=3;j>=0;j--)
            x[i][j]=(x[i][j]&allowed)|(j?x[i][j-1]:0);
    }
    // Combine the two traces, allowing all splits of up to three exceptions.
    int first(int n,const Feasible &y,Feasible &out,int budget)const{
        int sum=0;
        for(int i=0;i<n;i++){
            int lower=4;
            for(int j=0;j<=budget;j++){
                Bits u=0;
                for(int l=0;l<=j;l++)u|=x[i][l]&y.x[i][j-l];
                out.x[i][j]=u;
                if(u && lower==4)lower=j;
            }
            sum+=lower;
            if(sum>budget)break;
        }
        return sum;
    }
    int third(int n,const Feasible &y,int budget)const{
        int sum=0;
        for(int i=0;i<n;i++){
            if(x[i][0]&y.x[i][0])continue;
            bool ok=false;
            for(int j=1;j<=budget-sum;j++){
                for(int l=0;l<=j;l++)
                    if(x[i][l]&y.x[i][j-l]){ok=true;break;}
                if(ok){sum+=j;break;}
            }
            if(!ok)return 4;
        }
        return sum;
    }
};
struct Histogram {
    array<array<unsigned char,83>,16> cost{};
    void add(int i,int rank,Bits alphabet,bool fixed,bool invert=false){
        for(int j=0;j<83;j++)
            cost[i][j]+=1-((alphabet>>((rank+(fixed?0:(invert?83-j:j)))%83))&1);
    }
    int first(int n,const Histogram &y,Histogram &out,int budget)const{
        int sum=0;
        for(int i=0;i<n;i++){
            unsigned char small=255;
            for(int j=0;j<83;j++){
                unsigned char v=cost[i][j]+y.cost[i][j];
                out.cost[i][j]=v;
                small=min(small,v);
            }
            sum+=small;
            if(sum>budget)break;
        }
        return sum;
    }
    int third(int n,const Histogram &y,int budget)const{
        int sum=0;
        for(int i=0;i<n;i++){
            unsigned char small=255;
            for(int j=0;j<83;j++){
                unsigned char v=cost[i][j]+y.cost[i][j];
                small=min(small,v);
            }
            sum+=small;
            if(sum>budget)break;
        }
        return sum;
    }
};

template<class T> bool survives(const vector<T>& a,const vector<T>& b,const vector<T>& c,int n,int budget){
    T merged;
    for(const auto& x:a)for(const auto& y:b){
        if(x.first(n,y,merged,budget)>budget)continue;
        for(const auto& z:c)
            if(merged.third(n,z,budget)<=budget)return true;
    }
    return false;
}
template<class T> void controls(){
    for(int fixed=0;fixed<=1;fixed++)for(int e=0;e<=5;e++){
        vector<T> a(1),b(1),c(1);
        for(int i=0;i<8;i++)a[0].add(0,0,1,fixed);
        for(int i=0;i<e;i++)c[0].add(0,1,1,fixed);
        for(int budget:{0,3})assert(survives(a,b,c,1,budget)==(e<=budget));
    }
}
template<class T> void run(bool reverse){
    controls<T>();
    auto start=Clock::now();
    for(int test=0;test<12;test++){
        string key,mode;
        int s;
        cin>>key>>s>>mode;
        Rule rule(key,s,mode);
        for(int job=0;job<3;job++){
            vector<vector<int>> p(9);
            for(auto& row:p){
                int n;
                cin>>n;
                row.resize(n);
                for(auto& x:row)cin>>x;
            }
            for(int size:{30,45,55}){
                Bits alphabet=0;
                for(int i=0;i<83;i++){
                    int flag;
                    cin>>flag;
                    if(flag)alphabet|=Bits(1)<<i;
                }
                for(int len:{16,24,32,40,48}){
                    vector<vector<T>> v(9);
                    for(int i=0;i<9;i++){
                        for(int t=3*rule.m;t+len<=int(p[i].size());t++){
                            v[i].emplace_back();
                            for(int j=t;j<t+len;j++)
                                v[i].back().add(rule.group(j),p[i][j],alphabet,rule.fixed,
                                                link_mode==1 && s==1 && (j/rule.m)%2);
                        }
                        if(reverse)std::reverse(v[i].begin(),v[i].end());
                        assert(!v[i].empty());
                    }
                    for(int budget:{0,3}){
                        string record;
                        for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int k=j+1;k<9;k++){
                            bool yes=reverse?survives(v[k],v[j],v[i],rule.number,budget)
                                            :survives(v[i],v[j],v[k],rule.number,budget);
                            if(job<2)assert(yes);
                            record+=yes?'1':'0';
                        }
                        if(job==2)cout<<test<<" "<<size<<" "<<len<<" "<<budget<<" "<<record<<endl;
                        if(Clock::now()-start>chrono::seconds(300))return;
                    }
                }
            }
        }
    }
}
int main(int argc,char**argv){
    if(argc>2)link_mode=stoi(argv[2]);
    if(string(argv[1])=="0")run<Feasible>(false);
    else run<Histogram>(true);
}
