#pragma once
struct Spots {
    int count=0,distinct=0,last=0;
    vector<Pair> points;
    void add(int r,int s){
        ++count;
        // Eight other intervals can occupy at most eight runos.
        if(distinct<9){
            distinct+=r!=last;
            last=r;
            points.emplace_back(r,s);
        }
    }
};
using Census=array<Spots,9>;
bool disjoint(const Census& spots,const int* order,Pair* chosen,int a=0){
    if(a==9)return true;
    int b=order[a];
    for(auto p:spots[b].points){
        bool ok=true;
        for(int j=0;j<a;++j){
            int h=order[j];
            auto q=chosen[h];
            if(p.first==q.first&&p.second<q.second+d.len[h]&&q.second<p.second+d.len[b]){ok=false;break;}
        }
        if(ok){
            chosen[b]=p;
            if(disjoint(spots,order,chosen,a+1))return true;
        }
    }
    return false;
}
