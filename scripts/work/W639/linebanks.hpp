#pragma once
#include <stdexcept>
#include "base.hpp"
#include <random>
using Mask=unsigned __int128;
Mask one(int i){assert(i<128);return Mask(1)<<i;}
int first(Mask x){
    assert(x);auto l=(unsigned long long)x;
    return l?__builtin_ctzll(l):64+__builtin_ctzll(x>>64);
}
int cardinality(Mask x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Word {
    int n,bank[2];
    V t[2],phase;
    Word(const string &s,const V &y):n(s.size()),bank{s.front()-65,s.back()-65}{
        for(int p=0;p<2;p++)for(int j=0;j<n;j++){
            int u=j;
            while(u && s[u-1]==s[j])--u;
            t[p].push_back(2*(s[j]-65)+((j-u+(u?0:p))%2));
        }
        for(int i=-n;i<=int(y.size());i++){
            int l=max(0,-i),r=min(n,int(y.size())-i),mask=0;
            for(int p=0;p<2;p++){
                bool ok=true,alt=true;int f=p;
                int a[64],b[83];fill_n(a,64,-1);fill_n(b,83,-1);
                for(int j=0;j<r;j++){
                    if(j)f=s[j]==s[j-1]?1-f:0;
                    int x=2*(s[j]-65)+f;assert(x==t[p][j]);
                    if(j<l)continue;
                    int z=y[i+j];
                    if((a[x]>=0 && a[x]!=z)||(b[z]>=0 && b[z]!=x))ok=false;
                    a[x]=z;b[z]=x;
                    for(int k=l;k<j;k++)if((t[p][k]==x)!=(z==y[i+k]))alt=false;
                }
                assert(ok==alt);
                if(ok)mask|=1<<p;
            }
            phase.push_back(mask);
        }
    }
    int allowed(int i)const{return i<=-n || i+n>=int(phase.size())?3:phase[i+n];}
};
struct Place {int start,phase;};
struct Var{const Word *w;int line;vector<Place> options;};
struct Line {
    int begin,end,k,full;
    const Word *w;
    V width;
    Line(int j,int words,const Word *p):begin(j),k(words),w(p){
        assert(k>0 && k<=18);
        full=(1<<k)-1;width.resize(full+1);
        for(int m=1;m<=full;m++)width[m]=width[m&(m-1)]+w[__builtin_ctz(m)].n;
        end=begin+width[full];
    }
    bool domains(int s,const V &y,vector<Var> &vars)const{
        int origin=begin-s;
        V pre(full+1),post(full+1);
        pre[0]=post[0]=1;
        for(int q=1;q<=full;q++)for(int m=q;m;m&=m-1){
            int i=__builtin_ctz(m),rem=q^(1<<i);
            if(pre[rem] && w[i].allowed(origin+width[rem]))pre[q]=1;
            if(post[rem] && w[i].allowed(end-s-width[q]))post[q]=1;
            if(pre[q] && post[q])break;
        }
        assert(pre[full]==post[full]);
        if(!pre[full])return false;
        int offset=vars.size();
        for(int j=0;j<k;j++)vars.push_back({w+j,begin,{}});
        // Only retain options in at least one complete local ordering.
        // Tiling constraints later prevent mixing mutually exclusive orders.
        vector<vector<int>> seen(k,V(width[full]+1));
        for(int q=0;q<full;q++)if(pre[q])for(int rem=full^q;rem;rem&=rem-1){
            int j=__builtin_ctz(rem);
            if(seen[j][width[q]] || !post[full^q^(1<<j)])continue;
            seen[j][width[q]]=1;int pos=origin+width[q],mask=w[j].allowed(pos);
            if(mask==3){
                int first=max(0,-pos);
                if(first>=w[j].n || pos>=int(y.size()) || w[j].t[0][first]==w[j].t[1][first])mask=1;
            }
            for(int f:{0,1})if(mask>>f&1)vars[offset+j].options.push_back({pos,f});
        }
        for(int j=0;j<k;j++){
            assert(!vars[offset+j].options.empty());
            if(vars[offset+j].options.size()>128)throw runtime_error("domain");
        }
        return true;
    }
};
struct Edge {int i,j;vector<Mask> forward,back;};
struct Solver{
    const V &y;
    const vector<Var> &vars;
    int n,dir;
    vector<Mask> domain;
    vector<Edge> edges;
    Solver(const V &wire,const vector<Var> &v,int d):y(wire),vars(v),n(v.size()),dir(d){}
    bool build(){
        int width=y.size();
        for(int i=0;i<n;i++){
            int size=vars[i].options.size();
            domain.push_back(size==128?~Mask(0):one(size)-1);
            for(int j=0;j<i;j++){
                auto &a=vars[i],&b=vars[j];
                bool same=a.w->bank[dir]==b.w->bank[dir];
                if(a.line!=b.line && !same)continue;
                int m=b.options.size();
                Edge e{i,j,vector<Mask>(size),vector<Mask>(m)};
                bool any=false,all=true;
                for(int p=0;p<size;p++){
                    auto x=a.options[p];
                    int xl=max(0,x.start),xr=min(width,x.start+a.w->n);
                    int left[64],right[83];
                    if(same){
                        fill_n(left,64,-1);fill_n(right,83,-1);
                        for(int u=xl;u<xr;u++){
                            int t=a.w->t[x.phase][u-x.start];left[t]=y[u];right[y[u]]=t;
                        }
                    }
                    for(int q=0;q<m;q++){
                        auto z=b.options[q];
                        int zl=max(0,z.start),zr=min(width,z.start+b.w->n);
                        bool ok=(x.start+a.w->n<=z.start || z.start+b.w->n<=x.start);
                        bool alt=max(x.start,z.start)>=min(x.start+a.w->n,z.start+b.w->n);
                        if(same && ok)for(int v=zl;v<zr;v++){
                            int t=b.w->t[z.phase][v-z.start];
                            if((left[t]>=0 && left[t]!=y[v])||(right[y[v]]>=0 && right[y[v]]!=t))ok=false;
                            for(int u=xl;u<xr;u++)if((a.w->t[x.phase][u-x.start]==t)!=(y[u]==y[v]))alt=false;
                            if(!ok && !alt)break;
                        }
                        assert(ok==alt);
                        if(ok){e.forward[p]|=one(q);e.back[q]|=one(p);any=true;}
                        else all=false;
                    }
                }
                if(!any)return false;
                if(!all)edges.push_back(std::move(e));
            }
        }
        return true;
    }
    // Long searches can otherwise enumerate many complete orders of a
    // different line before seeing the same contradiction. Find a tiling
    // of each line under current domains, memoizing dead word subsets.
    // Branch only at a violated pair in the combined tentative tilings.
    bool tile(const vector<Mask>& d,vector<Mask>& witness,bool rev){
        for(int lo=0;lo<n;){
            int hi=lo,origin=9999,end=-9999;
            while(hi<n && vars[hi].line==vars[lo].line){
                for(auto &x:vars[hi].options){
                    origin=min(origin,x.start);
                    end=max(end,x.start+vars[hi].w->n);
                }
                hi++;
            }
            int k=hi-lo,length=0;
            assert(k<=18);
            for(int i=lo;i<hi;i++)length+=vars[i].w->n;
            assert(end-origin==length);
            vector<vector<Mask>> at(k,vector<Mask>(length+1));
            for(int j=lo;j<hi;j++)for(Mask m=d[j];m;m&=m-1){
                int a=first(m),pos=vars[j].options[a].start-origin;
                if(rev)pos+=vars[j].w->n;
                at[j-lo][pos]|=one(a);
            }
            vector<unsigned char> failed(1<<k);
            auto place=[&](auto &self,int rem,int pos)->bool{
                if(!rem)return true;
                if(failed[rem])return false;
                for(int m=rem;m;m&=m-1){
                    int j=__builtin_ctz(m);
                    if(!at[j][pos])continue;
                    int step=vars[lo+j].w->n*(rev?-1:1);
                    if(self(self,rem^(1<<j),pos+step)){
                        witness[lo+j]=one(first(at[j][pos]));
                        return true;
                    }
                }
                failed[rem]=1;
                return false;
            };
            if(!place(place,(1<<k)-1,rev?length:0))return false;
            lo=hi;
        }
        return true;
    }
    // A word option can pass all binary tests yet be impossible
    // in any complete line order. Project the reachable subsets onto
    // the individual options in both possible traversal directions.
    bool trim(vector<Mask>& d,bool rev){
        for(int lo=0;lo<n;){
            int hi=lo,origin=9999,length=0;
            while(hi<n && vars[hi].line==vars[lo].line){
                for(auto &x:vars[hi].options)origin=min(origin,x.start);
                length+=vars[hi].w->n;hi++;
            }
            int k=hi-lo;
            vector<vector<Mask>> at(k,vector<Mask>(length+1));
            vector<Mask> live(k);
            for(int j=lo;j<hi;j++)for(Mask m=d[j];m;m&=m-1){
                int a=first(m),pos=vars[j].options[a].start-origin;
                if(rev)pos+=vars[j].w->n;
                at[j-lo][pos]|=one(a);
            }
            vector<signed char> seen(1<<k,-1);
            auto walk=[&](auto &self,int rem,int pos)->bool{
                if(!rem)return true;
                if(seen[rem]!=-1)return seen[rem];
                bool ok=false;
                for(int m=rem;m;m&=m-1){
                    int j=__builtin_ctz(m);
                    if(!at[j][pos])continue;
                    int step=vars[lo+j].w->n*(rev?-1:1);
                    if(self(self,rem^(1<<j),pos+step)){
                        live[j]|=at[j][pos];ok=true;
                    }
                }
                seen[rem]=ok;return ok;
            };
            if(!walk(walk,(1<<k)-1,rev?length:0))return false;
            for(int j=lo;j<hi;j++)d[j]=live[j-lo];
            lo=hi;
        }
        return true;
    }
    unsigned nodes=0;
    Clock::time_point deadline=Clock::time_point::max();
    bool dfs(vector<Mask> &d,bool rev){
        if((++nodes&1023)==0 && Clock::now()>=deadline)throw runtime_error("time");
        if(nodes>=16 && !trim(d,rev))return false;
        bool change;
        do{
            change=false;
            for(int idx=0;idx<int(edges.size());idx++){
                auto &e=edges[rev?edges.size()-1-idx:idx];
                if(!rev){
                    for(Mask q=d[e.i];q;q&=q-1)if(!(e.forward[first(q)]&d[e.j])){
                        d[e.i]^=one(first(q));change=true;
                    }
                    for(Mask q=d[e.j];q;q&=q-1)if(!(e.back[first(q)]&d[e.i])){
                        d[e.j]^=one(first(q));change=true;
                    }
                }else{
                    Mask f=0,b=0;
                    for(Mask q=d[e.i];q;q&=q-1)f|=e.forward[first(q)];
                    for(Mask q=d[e.j];q;q&=q-1)b|=e.back[first(q)];
                    if((d[e.i]&~b)||(d[e.j]&~f))change=true;
                    d[e.i]&=b;d[e.j]&=f;
                }
                if(!d[e.i] || !d[e.j])return false;
            }
        }while(change);
        int which=-1,minsize=129;
        if(nodes>=16){
            vector<Mask> witness(n);
            if(!tile(d,witness,rev))return false;
            Mask split=0;
            int merit=-1000;
            for(auto &e:edges)if(!(e.forward[first(witness[e.i])]&witness[e.j])){
                // Split on the whole set of choices incompatible with
                // the other endpoint. No need to enumerate hidden words.
                for(bool side:{false,true}){
                    int i=side?e.i:e.j;
                    Mask ok=d[i]&(side?e.back[first(witness[e.j])]:e.forward[first(witness[e.i])]);
                    int u=cardinality(ok),v=cardinality(d[i]^ok);
                    assert(u && v);
                    int score=1000*std::min(u,v)/(u+v)-(u+v);
                    if(score>merit){which=i;split=ok;merit=score;}
                }
            }
            if(which<0){d=std::move(witness);return true;}
            for(Mask part:{split,d[which]^split}){
                vector<Mask> child=d;
                child[which]=part;
                if(dfs(child,rev)){d=std::move(child);return true;}
            }
            return false;
        }else for(int k=0;k<n;k++){
            int i=rev?n-1-k:k;
            int m=cardinality(d[i]);
            if(m>1 && m<minsize){which=i;minsize=m;}
        }
        if(which<0)return true;
        for(Mask q=d[which];q;q&=q-1){
            vector<Mask> child=d;
            child[which]=one(first(q));
            if(dfs(child,rev)){d=std::move(child);return true;}
        }
        return false;
    }
    void verify(const vector<Mask> &d){
        vector<int> left(2048,-1),right(32*83,-1),covered(y.size());
        for(int i=0;i<n;i++){
            auto &w=*vars[i].w;auto a=vars[i].options[first(d[i])];
            for(int j=0;j<i;j++){
                auto z=vars[j].options[first(d[j])];
                assert(a.start+w.n<=z.start || z.start+vars[j].w->n<=a.start);
            }
            for(int j=0;j<w.n;j++){
                int u=a.start+j;if(u<0 || u>=int(y.size()))continue;
                assert(++covered[u]==1);
                int x=w.bank[dir]*64+w.t[a.phase][j],z=w.bank[dir]*83+y[u];
                assert((left[x]<0 || left[x]==z) && (right[z]<0 || right[z]==x));
                left[x]=z;right[z]=x;
            }
        }
        assert(*min_element(covered.begin(),covered.end())==1);
    }
    bool solve(){
        if(!build())return false;
        auto d=domain,e=domain;
        bool ok=dfs(d,false);assert(ok==dfs(e,true));
        if(ok){verify(d);verify(e);}
        return ok;
    }
};
bool brute(const vector<string> &words,int s,const V &y,int d){
    int n=words.size();
    V order(n);iota(order.begin(),order.end(),0);
    do{
        for(int mask=0;mask<(1<<n);mask++){
            V left,right;int k=-s;
            for(int j:order){
                const auto &w=words[j];int bank=(d?w.back():w.front())-65;
                int flag=mask>>j&1;
                for(int u=0;u<int(w.size());u++,k++){
                    if(u)flag=w[u-1]==w[u]?1-flag:0;
                    if(k<0 || k>=int(y.size()))continue;
                    left.push_back(64*bank+2*(w[u]-65)+flag);right.push_back(83*bank+y[k]);
                }
            }
            if(prevdist(left)==prevdist(right))return true;
        }
    }while(next_permutation(order.begin(),order.end()));
    return false;
}
void tests(){
    mt19937 gen(63910);
    for(int r=0;r<300;r++){
        int n=1+gen()%5,d=r%2,len=0;
        vector<string> words(n);
        V full;
        for(auto &w:words){
            w.resize(1+gen()%5);len+=w.size();
            for(auto &c:w)c=65+gen()%4;
            int bank=(d?w.back():w.front())-65;
            int p=gen()%2;
            for(int j=0;j<int(w.size());j++){
                if(j)p=w[j]==w[j-1]?1-p:0;
                full.push_back((19*bank+2*(w[j]-65)+p)%83);
            }
        }
        int s=gen()%len,m=1+gen()%(len-s);
        V y(full.begin()+s,full.begin()+s+m);
        if(r%3)for(int &x:y)x=gen()%6;
        shuffle(words.begin(),words.end(),gen);
        vector<Word> v;
        for(auto &w:words)v.emplace_back(w,y);
        Line l(0,n,v.data());vector<Var> vars;
        bool got=l.domains(s,y,vars) && Solver(y,vars,d).solve();
        assert(got==brute(words,s,y,d));
        if(!(r%3))assert(got);
        V bad={1,2,3,4};Word t("ABCB",bad);
        assert(!t.allowed(0));
    }
}
