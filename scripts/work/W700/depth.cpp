#include "fast.hpp"
#include <unordered_set>
using Key=__uint128_t;
struct KeyHash{
    size_t operator()(Key v)const{return size_t(v)*0xc2b2ae3d27d4eb4fULL+size_t(v>>64);}
};
struct Solver{
    Wire w;
    int n,A;
    bool first;
    vector<pair<int,int>> steps;
    array<unordered_set<Key,KeyHash>,16> failed;
    int visits=0;
    int escape[83]{};
    Solver(int size,const Wire& line,int width,int h,const vector<pair<int,int>>& seq):
           w(line),n(size),A(width),first(h),steps(seq){
        // Possible destinations of an individual card from each slot, for
        // all prefix lengths. A visit to zero is unconditional success here.
        Key next[83]{};
        for(int p=0;p<n;p++){
            int y=p;
            next[p]=Key(1)<<y;
            for(auto [a,b]:steps) if(!first || (a && b)){
                if(y==a) y=b;
                else if(y==b) y=a;
                next[p]|=Key(1)<<y;
            }
        }
        Key readable=(Key(1)<<(A+1))-1;
        for(int p=0;p<n;p++){
            Key here=Key(1)<<p;
            int k=0;
            while(k<17 && !(here&readable)){
                Key prev=here;
                for(int s=0;s<n;s++) if((prev>>s)&1) here|=next[s];
                k++;
                if(prev==here) k=17;
            }
            escape[p]=k;
        }
    }
    int visit(const Perm& d,int k){
        Key key=0;
        int r=0;
        for(int i=k;i<int(w.size());i++){
            int p=find(d.v,d.v+n,w[i])-d.v;
            assert(p<n);
            if(i==k){
                r=p;
                if(!r || r>A) return 0;
            }
            if(escape[p]>i-k) return 0;
            key=(key<<7)|p;
        }
        if(k+1==int(w.size())) return 1;
        if(failed[k].count(key)) return 0;
        if(visits>=100000) return -1;
        visits++;
        Perm full=d;
        if(first) swap(full[0],full[r]);
        for(auto [a,b]:steps) if(!first || (a && b)) swap(full[a],full[b]);
        for(int j=steps.size();j>=0;j--){
            Perm after=full;
            if(!first){
                auto at=find(after.v,after.v+n,w[k]);
                assert(at!=after.v+n);
                swap(after[0],*at);
            }
            int result=visit(after,k+1);
            if(result!=0) return result;
            if(j){
                auto [a,b]=steps[j-1];
                if(!first || (a && b)) swap(full[a],full[b]);
            }
        }
        failed[k].insert(key);
        return 0;
    }
};
int main(){
    Record rec;
    auto start=chrono::steady_clock::now();
    int ncase;
    cin>>ncase;
    for(int id=0;id<ncase;id++){
        int n,first,A,L,q;
        cin>>n>>first>>A>>L>>q;
        vector<pair<int,int>> pairs(L);
        for(auto& ab:pairs) cin>>ab.first>>ab.second;
        Perm d=identity();
        for(int j=0;j<n;j++){int c;cin>>c;d[j]=c;}
        Wire line(q);
        for(int& v:line) cin>>v;
        Solver s(n,line,A,first,pairs);
        cout<<"control "<<id<<' '<<s.visit(d,0)<<"\n";
    }
    cout<<"controls "<<ncase<<endl;
    int cases;
    cin>>cases;
    for(int id=0;id<cases;id++){
        if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>=300) break;
        int dir,first,t,m,h,A;
        cin>>dir>>first>>t>>m>>h>>A;
        assert(cin);
        vector<pair<int,int>> pairs;
        int u=t;
        do{
            pairs.emplace_back(82-u,rec.j[u]);
            u=(u+dir+82)%82;
        }while(u!=t);
        auto& w=rec.lines[m];
        Perm d=rec.deck;
        if(h) swap(d[0],*find(d.v,d.v+83,w[2]));
        cout<<"case "<<id;
        for(int len:{12,16}){
            Wire line(w.begin()+3,w.begin()+3+len);
            Solver s(83,line,A,first,pairs);
            int out=s.visit(d,0);
            cout<<' '<<out<<' '<<s.visits;
            if(out!=1) break;
        }
        cout<<"\n";
        if(id%1000==999) cerr<<id+1<<" checked"<<endl;
    }
    cout<<"elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
