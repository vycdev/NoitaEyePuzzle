#define TOTAL
#include "update.cpp"
int main(int argc,char**argv){
    rev=atoi(argv[1]);cap=27;pricing=true;
    load_events();
    limit=5;
    for(int i=2;i<argc;i++){
        code=atoi(argv[i]);
        best=11;winner=-1;
        evaluate_table();
        cout<<code<<" "<<best<<" "<<tested<<" "<<checked<<" "<<peak;
        if(best<11){
            cout<<" "<<bank;
            for(auto x:solution)cout<<" "<<x.start<<" "<<x.t<<" "<<x.x<<" "<<x.t2<<" "<<x.x2;
        }
        cout<<endl;
    }
}
