// Exact post-search support accounting, including for the untouched v4 arm.
#define main search463_main
#include "search463.cpp"
#undef main
#include <sstream>
int main(int argc,char**argv){
 if(argc!=4)return 2;
 ifstream in(argv[1]),rows(argv[2]);ofstream out(argv[3]);
 in>>n>>a>>f>>m;for(auto& row:ct){int z;in>>z;row.resize(z);for(int& x:row)in>>x;}read_source463(in);
 string line;while(getline(rows,line)){
  istringstream fields(line);string field,encoded;
  for(int j=0;j<5;j++){getline(fields,field,'\t');if(j==4)encoded=field;}
  State st;size_t at=0;for(int b=0;b<9;b++){
   st.text[b]=encoded.substr(at,ct[b].size());st.at[b]=ct[b].size();at+=ct[b].size();
  }
  if(at!=encoded.size())throw runtime_error("catalogue length");
  out<<encoded<<'\t'<<int(support463(st))<<'\n';
 }
}
