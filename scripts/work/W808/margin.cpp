#include "encode.h"

int main(int argc,char** argv){
    assert(argc==6);
    int n=stoi(argv[1]),target=stoi(argv[2]),fixed=stoi(argv[3]);
    Stream split(stoull(argv[4])),mapping(stoull(argv[5]));
    Bases B;read_exact(B);
    aliases(B);
    int count[2]{},seams[2]{};
    for(int j=0;j<n;j++){
        Draw a;
        a.read(27);
        a.load(0); // Keep the draw format and discard the half-active setting.
        a.load(1);
        for(int f:{1,3}){
            int &i=count[f/2];
            if(i==target)continue;
            uint64_t k=2*NC,rand=split.gen();
            while(rand<(-k)%k)rand=split.gen();
            Cut cut{int(rand%k)};
            int ori=fixed?i%2:split.gen()%2;
            if(!Rule{cut.b(),0,f}.legal(a,B)){seams[f/2]++;continue;}
            Nine rows=encode(a,B,cut,f,ori,fixed,mapping);
            Wide v;
            auto top=scan(rows,B,cut.id,v,i==0);
            cout<<f<<" ";number(v);cout<<" ";top.show();cout<<"\n";
            i++;
        }
    }
    assert(getchar()==EOF);
    for(int i=0;i<2;i++){assert(count[i]==target);cerr<<seams[i]<<" ";}
}
