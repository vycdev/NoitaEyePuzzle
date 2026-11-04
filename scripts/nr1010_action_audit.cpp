// Exhaust the frozen independent consumer's action generator after replay seals.
#define main nr1010_solver_entry
#include "nr1010_consumer.cpp"
#undef main
#include <fstream>
int main(int argc,char**argv){
  if(argc!=3)return 2;A=stoi(argv[1]);N=83;
  ofstream file(argv[2],ios::binary);
  for(int x=0;x<A;x++)for(int k=0;k<A;k++){
    actions(x,k);
    for(int a=0;a<A;a++)for(int site=0;site<N;site++){
      uint8_t p=Hinv[pull[a][H[site]]];file.write(reinterpret_cast<char*>(&p),1);
    }
  }
}
