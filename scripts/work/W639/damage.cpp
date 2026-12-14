#include "closure.hpp"
// Reconstruct the stopped paths directly from surviving adjacent
// observations. A closure larger than L plus the global matching
// upper bound is already a certificate, regardless of the stop pair.
void confirm(const vector<V> &rows,int d,M witness,Pairing &f){
    M follow[83]={};
    for(auto &t:rows)for(int j=1;j<int(t.size());j++){
        if(d)follow[t[j-1]]|=bit(t[j]);
        else follow[t[j]]|=bit(t[j-1]);
    }
    for(M m=f.all;m;m&=m-1){
        int i=pick(m);
        M candidates=bit(i);
        if(d)candidates|=f.g[i]&(bit(i)-1);
        for(M q=candidates;q;q&=q-1){
            M a=bit(i)|bit(pick(q));
            auto large=[&](M c){
                if(sizeOf(c)>29+f.total)return true;
                int saved=a==bit(i)?f.split(c):1+f.split(c^a);
                return sizeOf(c)-saved>29;
            };
            M open[83];int n=0;
            for(M u=witness;u;u&=u-1){
                M seen=a,todo=bit(pick(u))&~a;
                while(todo && sizeOf(seen)<=29+f.total){
                    int x=pick(todo);seen|=bit(x);
                    todo=(todo|follow[x])&~seen;
                }
                if(!large(seen)){
                    for(int j=0;j<n;j++)assert(large(seen|open[j]));
                    open[n++]=seen;
                }
            }
        }
    }
}
int trial(int i,int d,int j,int k,bool gap){
    vector<V> rows(1);
    auto &y=panel[i];
    for(int t=0;t<int(y.size());t++){
        if(t==j || t==k){rows.emplace_back();if(!gap)continue;}
        rows.back().push_back(y[t]);
    }
    Pairing f(rows,true);Bound b(rows,f,d);
    M w=b.lower(29);
    confirm(rows,d,w,f);
    return sizeOf(w);
}
int main(int argc,char **argv){
    assert(argc==2);auto start=Clock::now();
    load();tests();int d=stoi(argv[1]);
    ofstream out("results/work/W639/damage"+string(1,arms[d])+".tsv");
    out<<"panel arm tests certified minimum i j first_uncertified_i first_uncertified_j\n";
    bool all[9]={};int total=0;
    for(int mode=0;mode<3;mode++){
        auto began=Clock::now();
        for(int i=0;i<9;i++){
            int n=panel[i].size(),count=0,hit=0,low=84,u=-1,v=-1,fi=-1,fj=-1;
            if(mode==2 && !all[i])continue;
            for(int j=mode==1;j<n;j++){
                if(mode==2 && (fi!=-1 || chrono::duration<double>(Clock::now()-began).count()>=600))break;
                for(int k=mode==2?j+1:-1;k<(mode==2?n:0);k++){
                    if(mode==2 && chrono::duration<double>(Clock::now()-began).count()>=600)break;
                    int r=trial(i,d,j,k,mode==1);count++;total++;
                    if(r<low){low=r;u=j;v=k;}
                    if(r>=30)hit++;
                    else if(fi==-1){fi=j;fj=k;if(mode==2)break;}
                }
            }
            if(mode==0)all[i]=count==hit;
            out<<names[i]<<" "<<vector<string>{"erase","gap","two"}[mode]<<" "<<count<<" "<<hit<<" "
               <<(count?low:-1)<<" "<<u<<" "<<v<<" "<<fi<<" "<<fj<<endl;
            cerr<<arms[d]<<" "<<names[i]<<" "<<mode<<" "<<total<<" "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds cumulative\n";
        }
    }
}
