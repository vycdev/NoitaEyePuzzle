// Independent any-spare proof. Enumerate four-rank sets up front.
// An expression is a function of one free ternary variable, or a constant.
// Values 6*x..6*x+5 name the six possible orders of variable x.
#ifdef NDEBUG
#error These proofs require assertions
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
constexpr int N=82, C=6*N;
using Bits=unsigned __int128;
using Pattern=array<int,4>;
array<int,3> functions[6];
int rename_by[6][C+3], inverse_map[6];
vector<Pattern> orders[5];
int size_n, source[N][N], known[N];
bool small[N][N][N];
struct Fact {int x,y,r,clock;};
vector<Fact> facts;
double stop;
int visits,triples,quads,completed;
struct Over{};
double seconds(){return double(clock())/CLOCKS_PER_SEC;}

void init(){
    array<int,3> f={0,1,2};
    for(auto &a:functions){a=f;next_permutation(f.begin(),f.end());}
    for(int p=0;p<6;p++){
        for(int i=0;i<C;i++){
            array<int,3> v;
            for(int j=0;j<3;j++)v[j]=functions[p][functions[i%6][j]];
            int q=int(find(functions,functions+6,v)-functions);
            rename_by[p][i]=i-i%6+q;
            if(i<6 && !q)inverse_map[p]=i;
        }
        for(int a=0;a<3;a++)rename_by[p][C+a]=C+functions[p][a];
    }
    for(int m:{3,4})for(int x=0;x<(m==3?27:81);x++){
        int y=x,seen=0;
        Pattern a{};
        for(int i=0;i<m;i++){a[i]=y%3;seen|=1<<a[i];y/=3;}
        if(seen==7)orders[m].push_back(a);
    }
}
struct System {
    unsigned short rule[N]{};
    System(){for(int r=0;r<size_n;r++)rule[r]=6*r;}
    int eval(int term)const{return term>=C?term:rename_by[term%6][rule[term/6]];}
    void replace(int x,int value){
        for(int r=0;r<size_n;r++)if(rule[r]/6==x)rule[r]=rename_by[rule[r]%6][value];
    }
    bool equal(int x,int y){
        int l=eval(x),r=eval(y);
        if(l==r)return true;
        if(l>=C)swap(l,r);
        if(l>=C)return false;
        int target=rename_by[inverse_map[l%6]][r];
        if(l/6==r/6){
            int c=0;
            while(c<3 && functions[target%6][c]!=c)c++;
            if(c==3)return false;
            target=C+c;
        }
        replace(l/6,target);
        return true;
    }
};
struct Set {
    int m;
    Pattern ranks;
    Bits used=0, disallowed[3]={};
    int incoming[N],outgoing[N];
    vector<pair<int,int>> relations;
};
vector<Set> groups;
vector<int> chosen;

// Check each allowed pattern by reading the current expressions.
// Project unanimous rank colors to the shared system.
int patterns(System &s,const Set &g){
    int colors[4]={};
    for(auto a:orders[g.m]){
        int roots[4],original[4];
        bool ok=true;
        for(int i=0;i<g.m;i++){
            int t=s.rule[g.ranks[i]];
            roots[i]=-1;
            if(t>=C){if(t!=C+a[i]){ok=false;break;}}
            else{
                roots[i]=t/6;original[i]=functions[inverse_map[t%6]][a[i]];
                for(int j=0;j<i;j++)if(roots[i]==roots[j] && original[i]!=original[j])ok=false;
            }
        }
        if(ok)for(int i=0;i<g.m;i++)colors[i]|=1<<a[i];
    }
    if(!colors[0])return -1;
    int changed=0;
    for(int i=0;i<g.m;i++)if(!(colors[i]&(colors[i]-1)) && s.rule[g.ranks[i]]<C){
        if(!s.equal(6*g.ranks[i],C+__builtin_ctz(colors[i])))return -1;
        changed=1;
    }
    return changed;
}

bool add_set(const System& initial,int m,Pattern ranks){
    if(known[ranks[0]]>=0)
        for(int i=1;i<m;i++)if(known[ranks[0]]!=known[ranks[i]])return false;
    Set g;
    g.m=m;g.ranks=ranks;
    for(int i=0;i<m;i++)g.used|=Bits(1)<<ranks[i];
    System s=initial;
    auto collect=[&](int &head,int term){
        if(term<0)return true;
        if(head<0){head=term;return true;}
        if(s.eval(head)==s.eval(term))return true;
        if(!s.equal(head,term))return false;
        g.relations.emplace_back(head,term);
        return true;
    };
    int diag=-1;
    for(int i=0;i<size_n;i++){
        g.incoming[i]=g.outgoing[i]=-1;
        for(int j=0;j<m;j++){
            int r=ranks[j];
            if((g.used>>i)&1){
                if(!collect(diag,source[i][r]))return false;
            }else if(!collect(g.incoming[i],source[i][r]) || !collect(g.outgoing[i],source[r][i]))return false;
        }
    }
    if(patterns(s,g)<0)return false;
    for(int i=0;i<size_n;i++)if(s.rule[i]>=C)
        for(int c=0;c<3;c++)if(s.rule[i]!=C+c)g.disallowed[c]|=Bits(1)<<i;
    groups.push_back(std::move(g));
    return true;
}

bool merge_sets(System &s,const Set &g){
    for(auto [l,r]:g.relations)if(!s.equal(l,r))return false;
    for(auto id:chosen){
        const auto &h=groups[id];
        int prev=-1,other=-1;
        for(int i=0;i<h.m;i++){
            int a=g.incoming[h.ranks[i]],b=g.outgoing[h.ranks[i]];
            if(a>=0){
                if(prev>=0 && !s.equal(prev,a))return false;
                prev=a;
            }
            if(b>=0){
                if(other>=0 && !s.equal(other,b))return false;
                other=b;
            }
        }
    }
    return true;
}

bool passes(const System &s,size_t depth){
    if(depth<chosen.size()){
        const auto &g=groups[chosen[depth]];
        for(auto pattern:orders[g.m]){
            System trial=s;
            bool ok=true;
            for(int i=0;i<g.m;i++)if(!trial.equal(6*g.ranks[i],C+pattern[i])){ok=false;break;}
            if(ok && passes(trial,depth+1))return true;
        }
        return false;
    }
    int owner[N]={},table[27][27]={};
    for(int i=0;i<int(chosen.size());i++){
        auto &g=groups[chosen[i]];
        for(int j=0;j<g.m;j++)owner[g.ranks[j]]=i;
    }
    for(auto e:facts){
        int &q=table[owner[e.x]][owner[e.y]];
        int u=s.rule[e.r]-C;
        assert(u>=0 && u<3);
        if(!q)q=1+functions[inverse_map[e.clock]][u];
        if(functions[e.clock][q-1]!=u)return false;
    }
    return true;
}

bool cover(const System &s,Bits used,bool large,vector<int> const &candidates){
    if((visits++&15)==0 && seconds()>stop)throw Over{};
    if(int(chosen.size())==size_n/3){
        if(!large)return false;
        completed++;
        return passes(s,0);
    }
    Bits fixed[3]={};
    int count[N]={};
    for(int r=0;r<size_n;r++)if(s.rule[r]>=C)fixed[s.rule[r]-C]|=Bits(1)<<r;
    vector<int> left;
    bool any_large=large;
    for(int id:candidates){
        const auto &g=groups[id];
        if((used&g.used) || (large && g.m==4))continue;
        if((fixed[0]&g.disallowed[0]) || (fixed[1]&g.disallowed[1]) || (fixed[2]&g.disallowed[2]))continue;
        if(used){
            System next=s;
            if(!merge_sets(next,g) || patterns(next,g)<0)continue;
        }
        any_large|=g.m==4;
        left.push_back(id);
        for(int i=0;i<g.m;i++)count[g.ranks[i]]++;
    }
    if(!any_large)return false;
    int r=-1;
    for(int i=0;i<size_n;i++)if(!((used>>i)&1)){
        if(!count[i])return false;
        if(r<0 || count[i]<count[r])r=i;
    }
    assert(r>=0);
    for(int id:left){
        const auto &g=groups[id];
        if(!((g.used>>r)&1))continue;
        System next=s;
        if(!merge_sets(next,g))continue;
        chosen.push_back(id);
        int changed=1;
        while(changed>0){
            changed=0;
            for(auto q:chosen){
                int f=patterns(next,groups[q]);
                if(f<0){changed=-1;break;}
                changed+=f;
            }
        }
        if(changed>=0 && cover(next,used|g.used,large || g.m==4,left))return true;
        chosen.pop_back();
    }
    return false;
}

bool audit(){
    System initial;
    for(auto &row:source)fill(row,row+N,-1);
    for(auto e:facts){
        int term=6*e.r+inverse_map[e.clock];
        int &v=source[e.x][e.y];
        if(v<0)v=term;
        else if(!initial.equal(v,term))return false;
    }
    chosen.clear();groups.clear();
    for(int a=0;a<size_n;a++)for(int b=a+1;b<size_n;b++)
    for(int c=b+1;c<size_n;c++){
        small[a][b][c]=add_set(initial,3,{a,b,c,0});
        triples+=small[a][b][c];
    }
    for(int a=0;a<size_n;a++)for(int b=a+1;b<size_n;b++)
    for(int c=b+1;c<size_n;c++)for(int d=c+1;d<size_n;d++){
        if(small[a][b][c]+small[a][b][d]+small[a][c][d]+small[b][c][d]<2)continue;
        quads+=add_set(initial,4,{a,b,c,d});
    }
    vector<int> options(groups.size());
    iota(options.begin(),options.end(),0);
    return cover(initial,0,false,options);
}
int main(){
    init();
    int count;
    double limit,spent=0;
    while(cin>>limit>>size_n>>count){
        assert(size_n<=N && size_n%3==1);
        for(int r=0;r<size_n;r++)cin>>known[r];
        facts.resize(count);
        for(auto &e:facts)cin>>e.x>>e.y>>e.r>>e.clock;
        double start=seconds();
        stop=start+min(limit,159.0-spent);
        int ans=-1;
        visits=triples=quads=completed=0;
        if(stop>start){
            try{ans=audit();}catch(Over&){}
        }
        spent+=seconds()-start;
        cout<<ans<<' '<<triples<<' '<<quads<<' '<<visits<<' '<<completed<<' '<<spent<<endl;
    }
}
