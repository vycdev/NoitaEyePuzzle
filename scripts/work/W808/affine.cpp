#include "encode.h"

int main(int argc,char** argv){
    assert(argc>=2);
    Bases B;read_exact(B);
    aliases(B);
    if(string(argv[1])=="sample"){
        assert(argc==8);
        int A=stoi(argv[2]),n=stoi(argv[3]),target=stoi(argv[4]),fixed=stoi(argv[5]);
        Stream split(stoull(argv[6])),mapping(stoull(argv[7]));
        int count[4]{},seams[4]{};
        for(int j=0;j<n;j++){
            Draw a;
            a.read(A);
            for(int q=0;q<2;q++){
                a.load(q);
                for(int f:{1,3}){
                    int cell=2*q+f/2;
                    int &i=count[cell];
                    if(i==target)continue;
                    uint64_t k=2*NC,rand=split.gen();
                    while(rand<(-k)%k)rand=split.gen();
                    Cut cut{int(rand%k)};
                    int ori=fixed?i%2:split.gen()%2;
                    Rule r{cut.b(),0,f};
                    if(!r.legal(a,B)){seams[cell]++;continue;}
                    Nine rows=encode(a,B,cut,f,ori,fixed,mapping);
                    Wide v=0;
                    auto t=scan(rows,B,cut.id,v,i==0);
                    cout<<cell<<" "<<cut.id<<" "<<ori<<" ";
                    number(v);cout<<" ";t.show();cout<<"\n";
                    i++;
                }
            }
        }
        for(int i=0;i<4;i++){assert(count[i]==target);cerr<<seams[i]<<" ";}
    }else{
        assert(argc==5);
        int n=stoi(argv[2]);
        Nine rows=read_nine(0);
        Wide v;
        auto obs=scan(rows,B,-1,v,true);
        obs.show();cout<<"\n";
        for(int arm:{0,1}){
            Stream stream(stoull(argv[3+arm]));
            int hits=0;
            for(int j=0;j<n;j++){
                auto pi=stream.random(arm?83:74);
                Bases base=B;
                Nine r=rows;
                if(arm){
                    for(auto& row:r)for(int t=1;t<int(row.size());t++)row[t]=pi[row[t]];
                }else{
                    for(int b:{0,1})for(int i=0;i<83;i++)base[b][i]=B[b][pi[i]];
                }
                auto x=scan(r,base,-1,v,false);
                cout<<arm<<" ";x.show();cout<<"\n";
                hits+=x.val>=obs.val;
                if(n==199 && hits>=2)break;
            }
        }
    }
    assert(getchar()==EOF);
}
