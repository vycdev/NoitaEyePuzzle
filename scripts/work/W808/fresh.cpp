#define W808_EMBED
#include "wide.cpp"

int main(int argc,char** argv){
    assert(argc==6);
    int A=stoi(argv[1]),n=stoi(argv[2]),target=stoi(argv[3]),fixed=stoi(argv[4]);
    Stream stream(stoull(argv[5]));
    Bases B;read_exact(B);
    int count[16]{},seams[16]{};
    for(int i=0;i<16;i++)cin>>count[i];
    assert(getchar()=='\n');
    for(int j=0;j<n;j++){
        Draw a;
        a.read(A);
        for(int q=0;q<2;q++){
            Perm on{};
            assert(fread(on.data(),1,A,stdin)==size_t(A));
            for(int k:{3,4}){
                matching(a,k,on);
                for(int f:{1,3})for(int b:{0,1}){
                    int cell=(k-3)*8+4*q+f-1+b;
                    int &i=count[cell];
                    if(i==target)continue;
                    Rule r=choose(b,f,i,fixed);
                    if(!r.legal(a,B)){seams[cell]++;continue;}
                    auto pi=r.mapping(a,B,stream);
                    auto rows=r.simulate(a,B,pi);
                    if(i<100)r.replay(a,B,pi,rows);
                    putchar(cell);
                    windows(rows,B);
                    i++;
                }
            }
        }
    }
    assert(getchar()==EOF);
    for(int i=0;i<16;i++)cerr<<count[i]<<" ";
    for(int i=0;i<16;i++)cerr<<seams[i]<<" ";
}
