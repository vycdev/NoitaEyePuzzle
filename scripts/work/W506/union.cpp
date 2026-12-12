#include "columns.hpp"
struct Search {
    int m,q,n,route;
    Clock::time_point end;
    long long nodes=0;
    int stack[100];
    vector<Column> cols;
    // Route 0 uses the cyclic prefix density lemma with a fixed circular ordering.
    // Some starting hit has at least q*t/n hits in each length-t prefix:
    // start immediately after a minimum of the partial sums (n*hit-q).
    bool cyclic(int d,int first,int start,Bits used){
        if(d==q)return true;
        check();
        int last=d?first+d*n/q:n-1;
        if(d>=4){
            int have=d;
            for(int j=start;j<=first+(q-1)*n/q;++j){
                if(j>first+have*n/q)return false;
                have+=width(used|cols[j].b)<=m;
                if(have>=q)break;
            }
            if(have<q)return false;
        }
        for(int j=start;j<=last;++j){
            Bits next=used|cols[j].b;
            if(width(next)>m)continue;
            stack[d]=cols[j].id;
            if(cyclic(d+1,d?first:j,j+1,next))return true;
        }
        return false;
    }
    void check(){
        ++nodes;
        if(nodes>200000000 || ((nodes&65535)==0 && Clock::now()>=end))throw 1;
    }
    // Route 1 uses linear ordering. All columns already contained can be
    // consumed without reducing the set of feasible completions.
    bool linear(int d,Column *items,int count,Bits used){
        if(d==q)return true;
        check();
        Column pool[83];
        int len=0;
        int spare=count+d-q;
        for(int i=0;i<count;++i){
            auto a=items[i];
            if(!(a.b&~used)){
                stack[d++]=a.id;
                if(d==q)return true;
            }else if(width(used|a.b)<=m)pool[len++]=a;
            else if(--spare<0)return false;
        }
        for(int i=0;i<=spare;++i){
            stack[d]=pool[i].id;
            if(linear(d+1,pool+i+1,len-i-1,used|pool[i].b))return true;
        }
        return false;
    }
    int solve(vector<Column> a,int size,int limit,int method,Clock::time_point deadline){
        end=deadline; n=a.size(); q=size; m=limit; route=method; nodes=0;
        try{
            if(!route){
                mt19937 gen(506);
                shuffle(a.begin(),a.end(),gen);
                cols=a;
                cols.insert(cols.end(),a.begin(),a.end());
                return cyclic(0,0,0,0);
            }
            stable_sort(a.begin(),a.end(),[](Column x,Column y){return width(x.b)>width(y.b);});
            return linear(0,a.data(),n,0);
        }catch(int){return -1;}
    }
};
void tiny(){
    mt19937 gen(506);
    for(int rep=0;rep<80;++rep){
        vector<Column>a;
        int n=6+gen()%7;
        for(int j=0;j<n;++j)a.push_back({gen()%4096,j});
        vector<int> best(n+1,13);
        for(int mask=1;mask<(1<<n);++mask){
            Bits b=0;
            for(int i=0;i<n;++i)if(mask>>i&1)b|=a[i].b;
            int k=width(mask);
            best[k]=min(best[k],width(b));
        }
        for(int k=1;k<=n;++k)for(int method:{0,1})for(int less:{0,1}){
            Search s;
            assert(s.solve(a,k,best[k]-less,method,Clock::time_point::max())==1-less);
        }
    }
}
int main(int argc,char**argv){
    tiny();
    vector<Column>a(83);
    for(int i=0;i<83;++i){
        string line;cin>>line;assert(line.size()==83);
        a[i]={0,i};
        for(int j=0;j<83;++j)if(line[j]=='1')a[i].b|=Bits(1)<<j;
    }
    int method=stoi(argv[1]);
    for(int m:{30,45,54}){
        auto deadline=Clock::now()+chrono::seconds(600);
        for(int q=20;q>0;--q){
            Search s;
            auto start=Clock::now();
            int status=s.solve(a,q,m,method,deadline);
            cout<<m<<" "<<q<<" "<<status<<" "<<s.nodes<<" "<<chrono::duration<double>(Clock::now()-start).count();
            if(status==1){
                Bits b=0,seen=0;
                for(int i=0;i<q;++i){
                    cout<<" "<<s.stack[i];
                    b|=a[s.stack[i]].b;
                    seen|=Bits(1)<<s.stack[i];
                }
                assert(width(b)<=m && width(seen)==q);
            }
            cout<<endl;
            if(status!=0 || Clock::now()>=deadline)break;
        }
    }
    return 0;
}
