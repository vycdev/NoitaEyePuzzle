#include "lattice.h"
#include <iostream>
using namespace std;
int main(){
    load();init();
    int k;
    Word word;
    I queries=0;
    while(cin>>k){
        for(int& x:word)cin>>x;
        sort(word.begin(),word.end());
        do{
            for(int law=0;law<3;law++){
                test(word,law,0,82,false,[&](I z){
                    cout<<"match "<<k<<" "<<law<<" "<<z<<"\n";
                });
                queries++;
            }
        }while(next_permutation(word.begin(),word.end()));
    }
    cout<<"queries "<<queries<<"\n";
}
