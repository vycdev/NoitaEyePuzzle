// Independent orbit replay. For each indexed permutation, walk backwards
// through the four endings. No interval matching or union of rank pools.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using B = bitset<83>;
using Pattern = array<int,5>; // -1 private, 0..82 fixed
struct Row {
    vector<int> v;
    vector<array<int,83>> prev;
    B present;
    void read() {
        int n; cin >> n;
        v.resize(n);
        prev.resize(n+1); prev[0].fill(-1);
        present.reset();
        for(int i=0;i<n;++i){
            cin>>v[i]; present.set(v[i]);
            prev[i+1]=prev[i];
            prev[i+1][v[i]]=i;
        }
    }
    bool relaxed(const Pattern &a, B blocked, int j=4, int stop=-1) const {
        if(stop<0) stop=(int)v.size();
        for(;j>=0;--j){
            if(a[j]<0){
                do {--stop;} while(stop>=0 && blocked[v[stop]]);
            } else stop=prev[stop][a[j]];
            if(stop<j) return false;
        }
        return true;
    }
};
Row row[4];
struct Pair {Pattern a,b; B forbid;};
struct Search {
    Pattern a[4];
    // Walk shortest, most constrained rows first.
    int order[4]={2,3,1,0};
    bool visit(int stage, int j, int end, B blocked) {
        if(j==-1) {
            if(stage==3) return true;
            return visit(stage+1,4,row[order[stage+1]].v.size(),blocked);
        }
        int p=order[stage];
        int x=a[p][j];
        if(x>=0) {
            int k=row[p].prev[end][x];
            return k>=j && visit(stage,j-1,k,blocked);
        }
        B omitted=blocked;
        for(int k=end-1;k>=j;--k){
            int c=row[p].v[k];
            if(omitted[c]) continue;
            omitted.set(c);
            B u=blocked; u.set(c);
            if(!row[p].relaxed(a[p],u,j-1,k)) continue;
            bool ok=true;
            for(int t=stage+1;t<4;t++){
                int q=order[t];
                if(!row[q].relaxed(a[q],u)){ok=false;break;}
            }
            if(ok && visit(stage,j-1,k,u)) return true;
        }
        return false;
    }
    bool test(const Pair &x, const Pair &y, B stem){
        if((x.forbid&y.forbid).any()) return false;
        a[0]=x.a; a[1]=x.b; a[2]=y.a; a[3]=y.b;
        B blocked=stem|x.forbid|y.forbid;
        for(int i=0;i<4;i++) if(!row[i].relaxed(a[i],blocked)) return false;
        return visit(0,4,row[2].v.size(),blocked);
    }
};
vector<Pattern> generate(vector<int> z,bool koipi=false){
    vector<Pattern> all;
    Pattern positions={0,1,2,3,4};
    do {
        if(koipi && positions[0]>positions[1]) continue;
        if(!is_sorted(positions.begin()+z.size(),positions.end())) continue;
        Pattern p; p.fill(-1);
        for(size_t i=0;i<z.size();i++) p[positions[i]]=z[i];
        all.push_back(p);
    } while(next_permutation(positions.begin(),positions.end()));
    return all;
}
void add(vector<vector<Pair>> &out,int panel,const vector<Pattern>&a,const vector<Pattern>&b,B stem,B extras){
    for(size_t i=0;i<a.size();i++) if(row[panel].relaxed(a[i],stem|extras)){
        for(size_t j=0;j<b.size();j++) if(row[panel+1].relaxed(b[j],stem|extras)){
            out[i*b.size()+j].push_back({a[i],b[j],extras});
        }
    }
}
int main(){
    int n;
    while(cin>>n){
        B stem; int x;
        for(int i=0;i<n;i++){cin>>x;stem.set(x);}
        int i1,i2,l,m; cin>>i1>>i2>>l>>m;
        for(auto &r:row)r.read();
        vector<vector<Pair>> left(600),right(2400);
        B ps=row[0].present&row[1].present&~stem;
        B se=row[2].present&row[3].present&~stem;
        for(int p=0;p<83;p++) if(ps[p]){
            B extra; extra.set(p);
            add(left,0,generate({i1,p}),generate({i1,i2,p},true),stem,extra);
        }
        for(int s=0;s<83;s++) if(se[s]) for(int e=0;e<83;e++) if(se[e] && e!=s){
            B extra; extra.set(s);extra.set(e);
            add(right,2,generate({i1,l,m,s,e}),generate({s,e}),stem,extra);
        }
        Search search;
        for(int i=0;i<600;i++){
            string output(2400,0);
            if(!left[i].empty()) for(int j=0;j<2400;j++){
                for(auto &y:right[j]){
                    for(auto &z:left[i]) if(search.test(z,y,stem)){
                        output[j]=1; break;
                    }
                    if(output[j])break;
                }
            }
            cout.write(output.data(),output.size());
        }
    }
}
