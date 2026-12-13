#define ORDER_LIB
#include "orders.cpp"
#include <set>
#include <cmath>
using Domain=vector<V>;
struct Line {vector<int> pos; Domain choices;};
using Lines=vector<Line>;
Lines build(Book &b,int r,int p,int k,const Groups &g){
    bool used[160]={};
    for(auto &s:g)for(int i:s)used[i]=1;
    Lines ans;
    int start=0;
    for(auto &w:b.lengths[r]){
        vector<int> offsets;
        int n=0;
        for(int z:w){offsets.push_back(start+n);n+=z;}
        if(start>=p+k)break;
        if(start+n>p){
            Line a;
            for(int j=max(p,start);j<min(p+k,start+n);j++)if(used[j-p])a.pos.push_back(j-p);
            if(!a.pos.empty()){
                vector<int> ord(w.size());iota(ord.begin(),ord.end(),0);
                set<V> options;
                do{
                    V v,z;
                    for(int i:ord)
                        for(int j=0;j<w[i];j++)v.push_back(b.runs[r][0][offsets[i]+j]%32);
                    for(int j:a.pos)z.push_back(v[p+j-start]);
                    options.insert(z);
                }while(next_permutation(ord.begin(),ord.end()));
                a.choices.assign(options.begin(),options.end());ans.push_back(a);
            }
        }
        start+=n;
    }
    return ans;
}
long long visits=0;
void budget(){
    if(!(++visits%262144) && elapsed()>600){
        cout<<"UNKNOWN timeout "<<visits<<endl;
        exit(0);
    }
}
int search(const Groups &g,Lines &lines,int depth,Mask *v,int bound){
    budget();
    int lb=viaLetters(g,v);
    if(lb>=bound||depth==int(lines.size()))return min(bound,lb);
    auto &l=lines[depth];
    Mask saved[160];
    for(int j:l.pos)saved[j]=v[j];
    for(auto &w:l.choices){
        for(int i=0;i<int(w.size());i++)v[l.pos[i]]=1u<<w[i];
        bound=search(g,lines,depth+1,v, bound);
        if(bound==lb)break;
    }
    for(int j:l.pos)v[j]=saved[j];
    return bound;
}
void order(Lines &l){
    auto val=[](const Line &a){return a.pos.size()/log(1.+a.choices.size());};
    stable_sort(l.begin(),l.end(),[&](const Line &a,const Line &b){return val(a)>val(b);});
}
// Dual representation. Each rank proposes a common letter and a subset
// of occurrences that must retain it. Restrict line choices independently.
struct Option{int loss;Mask keep;B letter;};
using Options=vector<vector<Option>>;
Options choices(const Groups &g,const Mask *a){
    Options o;
    for(auto &s:g){
        auto &c=o.emplace_back();
        int n=s.size();assert(n<16);
        // Keeping one arbitrary occurrence imposes no constraint.
        c.push_back({n-1,0,0});
        for(Mask bits=1;bits<(1u<<n);bits++){
            if(__builtin_popcount(bits)<2)continue;
            Mask u=~0u;
            for(int i=0;i<n;i++)if(bits>>i&1)u&=a[s[i]];
            for(;u;u&=u-1)c.push_back({n-__builtin_popcount(bits),bits,B(__builtin_ctz(u))});
        }
        sort(c.begin(),c.end(),[](auto x,auto y){return x.loss<y.loss;});
    }
    return o;
}
struct Dual {
    const Groups &g;
    const Lines &lines;
    Options o;
    int line[160],col[160];
    vector<vector<int>> live;
    vector<int> n;
    vector<bool> fixed;
    Dual(const Groups &gg,const Lines &l,const Mask *v):g(gg),lines(l),o(choices(g,v)),fixed(g.size()){
        for(int j=0;j<int(l.size());j++){
            for(int i=0;i<int(l[j].pos.size());i++){
                line[l[j].pos[i]]=j;col[l[j].pos[i]]=i;
            }
            n.push_back(l[j].choices.size());
            auto &w=live.emplace_back(n.back());iota(w.begin(),w.end(),0);
        }
    }
    bool apply(int r,Option u){
        for(Mask t=u.keep;t;t&=t-1){
            int p=g[r][__builtin_ctz(t)],j=line[p],k=col[p];
            for(int i=0;i<n[j];){
                if(lines[j].choices[live[j][i]][k]==u.letter)i++;
                else swap(live[j][i],live[j][--n[j]]);
            }
            if(!n[j])return false;
        }
        return true;
    }
    bool feasible(int left,int depth=0){
        budget();
        if(depth==int(g.size()))return true;
        int best=-1,small=9999,sum=0,base=0;
        auto save=n;
        for(int i=0;i<int(g.size());i++)if(!fixed[i]){
            int cnt=0,loss=999;
            for(auto u:o[i]){
                if(u.loss>loss)break;
                bool ok=apply(i,u);n=save;
                if(ok){loss=u.loss;cnt++;}
            }
            assert(cnt);
            sum+=loss;
            if(sum>left)return false;
            if(cnt<small){small=cnt;best=i;base=loss;}
        }
        fixed[best]=true;
        for(auto u:o[best]){
            if(u.loss>left-sum+base)break;
            bool ok=apply(best,u)&&feasible(left-u.loss,depth+1);
            n=save;
            if(ok){fixed[best]=false;return true;}
        }
        fixed[best]=false;return false;
    }
};
int brute(const Groups &g,Lines &l,int depth,Mask *a){
    if(depth==int(l.size()))return viaSubsets(g,a);
    int val=999;
    auto &z=l[depth];
    for(auto &v:z.choices){
        for(int i=0;i<int(v.size());i++)a[z.pos[i]]=1u<<v[i];
        val=min(val,brute(g,l,depth+1,a));
    }
    return val;
}
void test(){
    for(int h=0;h<256;h++){
        Lines l;
        V x;
        Mask a[8]={},copy[8];
        for(int j=0;j<4;j++){
            B u=(h>>(2*j))&1,w=(h>>(2*j+1))&1;
            l.push_back({{2*j,2*j+1},{{u,w},{w,u}}});
            a[2*j]=a[2*j+1]=(1u<<u)|(1u<<w);
            x.push_back((j+u)%3);x.push_back((2*j+w)%3);
        }
        auto g=group(x);
        int z=brute(g,l,0,copy);
        assert(search(g,l,0,a,9)==z);
        Dual d(g,l,a);assert(d.feasible(z)&&!d.feasible(z-1));
    }
}
#ifndef JOINT_LIB
int main(int argc,char **argv){
    test();
    bool dual=argc>1;
    ifstream bounds(O+"joint.txt");
    Book b(0);
    vector<Masks> m;
    for(int r=0;r<50;r++)m.push_back(possible(b.runs[r][0],b.lengths[r]));
    for(auto &x:eyes()){
        int k=x.size();
        auto g=group(x);
        vector<vector<pair<int,int>>> list(k+1);
        for(int r=0;r<50;r++)for(int p=0;p+k<=int(m[r].size());p++){
            auto a=m[r].data()+p;
            int lb=dual?viaSubsets(g,a):viaLetters(g,a);
            list[lb].emplace_back(r,p);
        }
        int best=k,tested=0,hits=0,zero=0;
        long long old=visits;
        if(dual){
            int n;
            if(!(bounds>>n>>best)){cout<<"UNKNOWN no further complete primal bounds"<<endl;break;}
            assert(n==k);string tmp;getline(bounds,tmp);
        }
        for(int lb=0;lb<=best;lb++)for(auto [r,p]:list[lb]){
            auto a=m[r].data()+p;
            auto l=build(b,r,p,k,g);
            if(dual){
                Dual d(g,l,a);
                if(d.feasible(best)){
                    assert(!d.feasible(best-1));hits++;
                    if(best==0)zero++;
                }
            }else{
                order(l);
                int z=search(g,l,0,a,best+1);
                if(z<best){best=z;hits=0;}
                hits+=z==best;
                zero+=z==0;
            }
            tested++;
        }
        assert(hits);
        cout<<k<<" "<<best<<" "<<hits<<" "<<tested<<" "<<list[0].size()<<" "<<zero<<" "<<visits-old<<" "<<elapsed()<<endl;
    }
}
#endif
