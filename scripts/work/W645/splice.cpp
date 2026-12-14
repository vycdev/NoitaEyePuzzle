#define LIB_W645
#include "opposite.cpp"

bool possible(Row y,int d){
    if(d) reverse(y.begin(),y.end());
    return Decision().exists(y,d);
}

Row partition_greedy(Row y,int d){
    if(d) reverse(y.begin(),y.end());
    Row lengths;
    while(!y.empty()){
        int a=1,b=y.size()+1;
        while(a+1<b){
            int k=(a+b)/2;
            if(possible(Row(y.begin(),y.begin()+k),d)) a=k;
            else b=k;
        }
        lengths.push_back(a);
        y.erase(y.begin(),y.begin()+a);
    }
    return lengths;
}

int main(){
    int a,b,count=0;
    while(cin>>a>>b && a>=0){
        input();
        if(count++>=96) continue;
        Row y=eyes[0];
        int n=y.size(),best=n;
        vector<Row> legal(n,Row(n+1));
        for(int i=0;i<n;++i) for(int j=i+1;j<=n;++j)
            legal[i][j]=possible(Row(y.begin()+i,y.begin()+j),0);
        for(int mask=0;mask<1<<(n-1);++mask){
            int prev=0,num=0;
            for(int j=1;j<=n;++j) if(j==n || (mask>>(j-1)&1)){
                if(!legal[prev][j]) {num=n+1;break;}
                ++num;
                prev=j;
            }
            best=min(best,num);
        }
        for(int d:{0,1}) assert((int)partition_greedy(y,d).size()==best);
    }
    input();
    auto begin=chrono::steady_clock::now();
    for(auto y:eyes){
        auto left=partition_greedy(y,0),right=partition_greedy(y,1);
        assert(left.size()==right.size());
        for(int v:left) cout<<v<<" ";
        cout<<"|";
        for(int v:right) cout<<" "<<v;
        cout<<" | "<<max(0,int(y.size())-left.front()-right.front())<<endl;
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
}
