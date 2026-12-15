#include "practice.h"

int main(int argc,char** argv){
    assert(argc==6);
    int A=stoi(argv[1]),n=stoi(argv[2]),target=stoi(argv[3]),fixed=stoi(argv[4]);
    Stream stream(stoull(argv[5]));
    Bases B;read_exact(B);
    int count[8]{},seams[8]{};
    for(int j=0;j<n;j++){
        Draw a;
        a.read(A);
        for(int q=0;q<2;q++){
            a.load(q);
            for(int f:{1,3})for(int b=0;b<2;b++){
                int cell=4*q+f-1+b;
                int &i=count[cell];
                if(i==target)continue;
                Rule rule=choose(b,f,i,fixed);
                if(!rule.legal(a,B)){seams[cell]++;continue;}
                auto pi=rule.mapping(a,B,stream);
                auto rows=rule.simulate(a,B,pi);
                rule.replay(a,B,pi,rows);
                putchar(cell);
                emit_counts(rows,B);
                i++;
            }
        }
    }
    assert(getchar()==EOF);
    for(int i=0;i<8;i++){
        assert(count[i]==target);
        cerr<<seams[i]<<" ";
    }
    cerr<<"\n";
}
