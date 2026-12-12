#define TOTAL
#include "update.cpp"
// First relax any panel to a wildcard at cost two. Revisit only rules
// whose local lower bound beats the incumbent for the full problem.
int main(int argc,char**argv){
    rev=atoi(argv[1]);cap=27;pricing=true;
    load_events();
    int upper=19,lower=19,win=-1;
    M saved=0;
    Rule selected[9];
    long long relaxed=0;
    for(int i=0;i<256;i++){
        code=rev?255-i:i;
        int renamed=((code&15)<<4 | (code>>4))^85;
        int lo=min({code,code^170,renamed,renamed^170});
        int hi=max({code,code^170,renamed,renamed^170});
        if(argc>2){if(code!=atoi(argv[2]))continue;}
        else if(code!=(rev?hi:lo))continue;
        limit=3;best=19;winner=-1;
        long long start=tested;
        evaluate_table();
        relaxed+=tested-start;
        lower=min(lower,best);
        cout<<"B "<<code<<" "<<best<<" "<<upper;
        if(best<upper){
            best=upper;winner=-1;limit=4;
            evaluate_table();
            if(best<upper){
                upper=best;win=winner;saved=bank;
                copy(solution,solution+9,selected);
            }
        }
        cout<<" "<<upper<<endl;
    }
    assert(win>=0&&upper>=lower);
    cout<<"Y "<<lower<<" "<<upper<<" "<<win<<" "<<saved<<" "<<relaxed<<" "<<tested-relaxed<<" "<<checked<<" "<<peak<<endl;
    for(auto x:selected)cout<<"W "<<x.start<<" "<<x.t<<" "<<x.x<<" "<<x.t2<<" "<<x.x2<<endl;
}
