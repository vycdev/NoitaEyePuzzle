#include "columns.hpp"
#include <set>
struct Weighted {
    set<Bits> found;
    long long nodes=0;
    Clock::time_point deadline;
    int budget,target,total,at[167];
    vector<Column> a;
    void visit(int anchor,int depth,Bits used,Bits chosen,int *sites,int count){
        if(++nodes>3000000000LL || ((nodes&65535)==0 && Clock::now()>deadline))throw 1;
        if(depth==target){
            found.insert(chosen);
            if(found.size()>100000)throw 2;
            return;
        }
        int keep[83],len=0,limit=depth*total;
        int remaining=target-depth,excess=count-remaining;
        for(int i=0;i<count && len<remaining;++i){
            int p=sites[i];
            if(at[p]-at[anchor]>limit)return;
            if(width(used|a[p].b)<=budget){
                keep[len++]=p;
                limit+=total;
            }else if(--excess<0)return;
        }
        if(len<remaining)return;
        // Beyond the first viable quota, pass unfiltered sites forward.
        for(int i=count-excess;i<count;++i)keep[len++]=sites[i];
        for(int i=0;i<=len-remaining;++i){
            int p=keep[i];
            if(at[p]-at[anchor]>depth*total)break;
            Bits more=used|a[p].b;
            if(width(more)<=budget)
                visit(anchor,depth+1,more,chosen|(Bits(1)<<a[p].id),keep+i+1,len-i-1);
        }
    }
    void run(vector<Column> input,int m,int q,int mode){
        deadline=Clock::now()+chrono::seconds(900);
        budget=m; target=q;
        int n=input.size();
        if(!mode){
            mt19937 gen(506);
            shuffle(input.begin(),input.end(),gen);
        }else{
            int step=n==83?37:n-1;
            auto src=input;
            for(int i=0;i<n;++i)input[i]=src[(i*step)%n];
        }
        a=input;
        a.insert(a.end(),input.begin(),input.end());
        at[0]=0;
        for(int i=0;i<2*n;++i){
            int w=max(1,width(a[i].b));
            at[i+1]=at[i]+q*(mode?w:w*w);
        }
        total=at[n]/q;
        for(int j=0;j<n;++j)if(width(a[j].b)<=budget){
            int sites[83];
            iota(sites,sites+n-1,j+1);
            visit(j,1,a[j].b,Bits(1)<<a[j].id,sites,n-1);
        }
    }
};
int main(int argc,char **argv){
    int mode=stoi(argv[1]);
    mt19937 gen(2506);
    for(int rep=0;rep<300;++rep){
        vector<Column>a;
        int n=6+gen()%7,q=1+gen()%n,m=5+gen()%9;
        for(int i=0;i<n;++i)a.push_back({gen()%8192,i});
        set<Bits> exact;
        for(int mask=1;mask<(1<<n);++mask)if(width(mask)==q){
            Bits b=0;
            for(int i=0;i<n;++i)if(mask>>i&1)b|=a[i].b;
            if(width(b)<=m)exact.insert(mask);
        }
        Weighted w;
        w.run(a,m,q,mode);
        assert(w.found==exact);
    }
    vector<Column>a(83);
    for(int i=0;i<83;++i){
        string line;cin>>line;assert(line.size()==83);
        a[i]={0,i};
        for(int j=0;j<83;++j)if(line[j]=='1')a[i].b|=Bits(1)<<j;
    }
    Weighted w;
    auto start=Clock::now();
    try{
        w.run(a,argc>2?stoi(argv[2]):54,argc>3?stoi(argv[3]):20,mode);
        cout<<"complete "<<w.found.size()<<" "<<w.nodes<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
        for(auto b:w.found){
            for(int j=0;j<83;++j)if((b>>j)&1)cout<<j<<" ";
            cout<<'\n';
        }
    }catch(int reason){cout<<"cap "<<reason<<" "<<w.nodes<<endl;}
}
