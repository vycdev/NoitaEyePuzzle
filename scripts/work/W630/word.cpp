#define SKIP_DRIVER
#include "reach.cpp"
using Clock=chrono::steady_clock;
long long ways(int w,int r){
    long long t=1;
    for(int i=1;i<=r;++i) t=t*(w-i+1)/i;
    return t;
}
int main(){
    auto start=Clock::now();
    Board rows(9);
    for(auto& row:rows){
        int n;cin>>n;row.resize(n);
        for(int& v:row) cin>>v;
    }
    M arc[83]={};
    for(int z=0;z<83;++z) for(int j=0;j<30;++j) arc[z]|=M(1)<<((z+j)%83);
    for(int w:{22,33}){
        vector<pair<long long,int>> order;
        vector<Graph> front,back;
        for(int i=0;i<9;++i){
            order.emplace_back(ways(w,rows[i].size()%w),i);
            front.emplace_back(rows[i],w,false);
            back.emplace_back(rows[8-i],w,true);
        }
        sort(order.begin(),order.end());
        vector<pair<int,int>> pairs;
        for(int a=0;a<83;++a)for(int b=0;b<83;++b){
            if(!test(front,arc,a,b,false) || !test(back,arc,a,b,true)) pairs.emplace_back(a,b);
        }
        assert((int)pairs.size()==(w==22?54:60));
        for(auto [num,id]:order){
            if(num>10000 || pairs.empty()) break;
            auto f0=front[id], b0=back[8-id];
            int n=rows[id].size(),q=n/w,r=n%w;
            // Direct permutations of heights vs combinations of long positions.
            vector<int> h(w,q);
            fill(h.end()-r,h.end(),q+1);
            vector<int> positions(r);
            for(int j=0;j<r;++j) positions[j]=j;
            set<vector<int>> seen;
            do{ seen.insert(h); }while(next_permutation(h.begin(),h.end()));
            vector<vector<int>> words;
            while(true){
                vector<int> v(w,q);
                for(auto j:positions) ++v[j];
                assert(seen.erase(v)==1);
                words.push_back(v);
                int i=r-1;
                while(i>=0 && positions[i]==w-r+i) --i;
                if(i<0) break;
                ++positions[i];
                for(int j=i+1;j<r;++j) positions[j]=positions[j-1]+1;
            }
            assert(seen.empty() && (int)words.size()==num);
            vector<pair<int,int>> keep;
            long long examined=0;
            int unresolved=0;
            for(auto [a,b]:pairs){
                bool fail=true;
                for(auto& v:words){
                    if(Clock::now()-start>chrono::seconds(600)){
                        cout<<"CAPPED"<<endl;
                        return 0;
                    }
                    auto& x=front[id];
                    auto& y=back[8-id];
                    x.edges.clear();y.edges.clear();
                    x.sink=y.sink=w;
                    int l=0,t=n;
                    for(int i=0;i<w;++i){
                        x.edges.push_back({i,i+1,l,l+v[i]});
                        l+=v[i];
                        y.edges.push_back({i,i+1,t-v[w-1-i],t});
                        t-=v[w-1-i];
                    }
                    assert(l==n && t==0);
                    ++examined;
                    int p=test(front,arc,a,b,false),s=test(back,arc,a,b,true);
                    if(p<=0 || s<=0){
                        unresolved+=(p!=0 || s!=0);
                        fail=false;
                        break;
                    }
                }
                if(!fail) keep.emplace_back(a,b);
            }
            cout<<w<<" "<<id<<" "<<num<<" "<<pairs.size()<<" "<<examined<<" "<<keep.size()<<" "<<unresolved<<endl;
            front[id]=f0;
            back[8-id]=b0;
            pairs=keep;
        }
    }
}
