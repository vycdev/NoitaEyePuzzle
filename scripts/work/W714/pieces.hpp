#pragma once
#include <functional>
#include "join.hpp"

// Prefix code for an interval search. Only the first 12 characters
// are indexed. Every returned occurrence is checked over the full piece.
struct Pieces {
    using Word=uint64_t;
    using Entry=pair<Word,int>;
    vector<Entry> index;
    const Text &source;
    bool reverse;
    Word code(const U *p,int n)const{
        U ids[83]={};
        Word value=0;
        for(int i=0;i<min(n,12);++i){
            U c=p[i],k=ids[c];
            if(reverse){
                if(!k) ids[c]=k=i+1;
            }else ids[c]=i+1;
            value|=Word(k)<<(44-4*i);
        }
        return value;
    }
    Pieces(const Text &source,bool audit):source(source),reverse(audit){
        for(int i=0;i<(int)source.size();++i)
            index.emplace_back(code(source.data()+i,int(source.size())-i),i);
        sort(index.begin(),index.end());
    }
    template<class Fn> bool each(const U *r,int n,const Key &fixed,const Fn &emit)const {
        auto key=code(r,n);
        auto it=lower_bound(index.begin(),index.end(),Entry(key,0));
        auto end=lower_bound(it,index.end(),Entry(key+(Word(1)<<(48-4*min(n,12))),0));
        for(;it!=end;++it){
            int i=it->second;
            if(i+n>(int)source.size()) continue;
            bool ok=true;
            Key current=fixed;
            if(!reverse){
                U owners[83]={};
                for(int c=0;c<30;++c) if(current[c]) owners[current[c]]=c+1;
                for(int t=0;t<n;++t) {
                    int c=source[i+t];
                    if((current[c] && current[c]!=r[t]) || (owners[r[t]] && owners[r[t]]!=c+1)) {
                        ok=false;
                        break;
                    }
                    current[c]=r[t];
                    owners[r[t]]=c+1;
                }
            }else {
                for(int t=n-1;t>=0;--t){
                    int c=source[i+t];
                    if(current[c]?current[c]!=r[t]:find(current.begin(),current.end(),r[t])!=current.end()) {
                        ok=false;
                        break;
                    }
                    current[c]=r[t];
                }
            }
            if(ok && emit(current)) return true;
        }
        return false;
    }
};

struct Splice {
    const Setting &s;
    const Pieces &fragments;
    const Text &x;
    int width;
    Budget &budget;
    Key fixed{};
    Deck pos,dest[2];
    int act[83];
    U ranks[24];
    I histories=0,passed=0,offsets=0;
    int longest=0;
    bool found=false;
    std::function<void(const Key&,const U*,int)> project{};

    bool split(int t) {
        const U *a=ranks,*b=ranks+t;
        int n=t,m=int(x.size())-t;
        if(n<m){swap(a,b);swap(n,m);}
        return fragments.each(a,n,fixed,[&](const Key &merged){
            ++passed;
            return fragments.each(b,m,merged,[&](const Key &){
                budget.join();
                return true;
            });
        });
    }
    void visit(Deck d,int t,int used){
        if(t==int(x.size())){
            ++histories;
            if(project){project(fixed,ranks,t);return;}
            for(int j=1;j<t && !found;++j) found=split(j);
            return;
        }
        int r=fragments.reverse?int(d[x[t]]):int(find(d.begin(),d.end(),x[t])-d.begin());
        int old=act[r];
        if(!r || (old<0 && used==width)) return;
        longest=max(longest,t+1);
        ranks[t]=r;
        int n=used+(old<0);
        // No move is required after the last supplied position.
        if(t+1==int(x.size())){
            budget.visit();
            visit(d,t+1,n);
            return;
        }
        for(int a:{0,1}) if(old<0 || old==a) {
            budget.visit();
            act[r]=a;
            if(!fragments.reverse) visit(s.move(d,r,a),t+1,n);
            else{
                Deck next;
                for(int j=0;j<83;++j) next[j]=dest[a][d[j]];
                next[t?x[t-1]:s.d[0]]=dest[a][r];
                next[x[t]]=0;
                visit(next,t+1,n);
            }
            if(found) break;
        }
        act[r]=old;
    }
    void run(const List &right){
        for(int k=0;k<83;++k) {
            pos[s.d[k]]=k;
            for(int a:{0,1}) dest[a][s.q[a][k]]=k;
        }
        for(auto &h:right){
            fill(act,act+83,-1);
            fixed={}; int n=0;
            for(int c=0;c<30;++c) if(int v=h.key[c]){
                fixed[c]=v/2;
                act[v/2]=v%2;
                ++n;
            }
            I before=histories;
            visit(fragments.reverse?pos:s.d,0,n);
            offsets+=histories!=before;
            if(found) break;
        }
    }
};

