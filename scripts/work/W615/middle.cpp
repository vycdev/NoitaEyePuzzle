// Anonymous exact repeated-position search followed by singleton matching.
#include <algorithm>
#include <array>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using V=vector<int>;
using Options=vector<V>;
struct Group { V positions; Options options; };
struct Query {
    V wire,slot,lo,hi,solution;
    string text;
    int n;
    vector<bool> used;
    vector<Group> groups;
    bool strict,split;
    Query(V x,V y,string t,bool joint):wire(x),text(t),n(t.size()),used(83,false),strict(joint){
        split=!y.empty();
        if(!y.empty())wire.insert(wire.end(),y.begin(),y.end());
        slot.assign(n,-1);
        map<char,V> indices;
        for(int i=0;i<n;++i){
            indices[t[i]].push_back(i);
            lo.push_back(i+(!y.empty() && i>=11?int(x.size())-11:0));
            hi.push_back(i+(!y.empty() && i<11?int(x.size())-11:int(wire.size())-n));
        }
        for(auto& e:indices)if(e.second.size()>1){
            auto& g=groups.emplace_back();
            g.positions=e.second;
            V a;
            enumerate(g,a);
            if(g.options.empty())break;
        }
    }
    void enumerate(Group& g,V& a){
        int k=a.size();
        if(k==int(g.positions.size())){g.options.push_back(a);return;}
        int i=g.positions[k],start=lo[i];
        if(k)start=max(start,a.back()+i-g.positions[k-1]);
        for(int j=start;j<=hi[i];++j){
            if(k && wire[j]!=wire[a[0]])continue;
            a.push_back(j);enumerate(g,a);a.pop_back();
        }
    }
    void limits(V& l,V& h){
        l=lo;h=hi;
        for(int i=0;i<n;++i){
            if(slot[i]!=-1)l[i]=slot[i];
            else if(i)l[i]=max(l[i],l[i-1]+1);
        }
        for(int i=n-1;i>=0;--i){
            if(slot[i]!=-1)h[i]=slot[i];
            else if(i+1<n)h[i]=min(h[i],h[i+1]-1);
        }
    }
    bool match(int i,V& assigned,V& pos,vector<bool>& seen){
        int a=lo[i],b=hi[i];
        // Unplaced singletons within the same interval are interchangeable.
        while(i>0 && slot[i-1]<0 && (!split||i!=11)){--i;--a;}
        int j=i;
        while(j+1<n && slot[j+1]<0 && (!split||j!=10))++j;
        b=hi[j];
        if(i>0 && slot[i-1]>=0)a=max(a,slot[i-1]+1);
        if(j+1<n && slot[j+1]>=0)b=min(b,slot[j+1]-1);
        for(int p=a;p<=b;++p){
            int z=wire[p];
            if(used[z]||seen[z])continue;
            seen[z]=true;
            if(assigned[z]<0||match(assigned[z],assigned,pos,seen)){
                assigned[z]=i;pos[z]=p;return true;
            }
        }
        return false;
    }
    bool finish(const V& l){
        if(!strict){solution=l;return true;}
        V assigned(83,-1),pos(83,-1);
        for(int i=0;i<n;++i)if(slot[i]<0){
            vector<bool> seen(83,false);
            if(!match(i,assigned,pos,seen))return false;
        }
        solution=slot;
        sort(pos.begin(),pos.end());
        auto it=lower_bound(pos.begin(),pos.end(),0);
        for(int& v:solution)if(v<0)v=*it++;
        return true;
    }
    bool walk(const V& todo){
        V l,h;limits(l,h);
        if(todo.empty())return finish(l);
        int which=-1;
        V best;
        for(int k:todo){
            auto& g=groups[k];
            V opts;
            for(int j=0;j<int(g.options.size());++j){
                auto& a=g.options[j];
                if(strict&&used[wire[a.front()]])continue;
                bool ok=true;
                for(int r=0;r<int(a.size());++r){
                    int i=g.positions[r];
                    if(a[r]<l[i]||a[r]>h[i]){ok=false;break;}
                }
                if(ok)opts.push_back(j);
                if(which>=0 && opts.size()>=best.size())break;
            }
            if(opts.empty())return false;
            if(which<0 || opts.size()<best.size()){best=std::move(opts);which=k;}
        }
        V rest;
        for(int k:todo)if(k!=which)rest.push_back(k);
        auto& g=groups[which];
        for(int j:best){
            auto& a=g.options[j];
            for(int r=0;r<int(a.size());++r)slot[g.positions[r]]=a[r];
            used[wire[a[0]]]=true;
            if(walk(rest))return true;
            used[wire[a[0]]]=false;
            for(int i:g.positions)slot[i]=-1;
        }
        return false;
    }
    bool solve(){
        V todo(groups.size());iota(todo.begin(),todo.end(),0);
        return walk(todo);
    }
};
#ifndef PROJECTION
int main(){
    int n,m;string s;
    while(cin>>n>>m>>s){
        V x(n),y(m);
        for(auto& v:x)cin>>v;
        for(auto& v:y)cin>>v;
        Query weak(x,y,s,false);
        if(!weak.solve()){cout<<"0\n";continue;}
        Query strict(x,y,s,true);
        if(!strict.solve()){cout<<"1\n";continue;}
        cout<<"2";
        for(int p:strict.solution)cout<<" "<<p;
        cout<<"\n";
    }
}
#endif
