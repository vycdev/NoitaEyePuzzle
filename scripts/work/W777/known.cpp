// Share both exhaustive scorers, but hold the real 20-cell menu fixed across fresh plants.
#define main null_sweep
#include "screen.cpp"
#undef main
int main(){
    array<Perm,2> bases;
    read_exact(bases);
    Rows r;
    while(fread(&r,sizeof(r),1,stdin)==1){
        Scanner sc(r,bases);
        sc.init(START);
        Scores scores=sc.score(identity());
        auto m=*max_element(scores.begin(),scores.end());
        cout<<m.a<<" "<<m.b<<endl;
    }
}
