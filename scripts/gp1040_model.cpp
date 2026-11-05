#include <iostream>
#include <iomanip>
#include "gp1040_prior.hpp"
int main(int argc,char**argv){
 gp1040::Prior m;std::string line;
 if(std::string(argv[1])=="train"){
  m.A=std::stoi(argv[2]);uint64_t n=0,chars=0;
  while(std::getline(std::cin,line)){m.train(line);n++;chars+=line.size();}
  m.save(argv[3]);std::cout<<"{\"lines\":"<<n<<",\"characters\":"<<chars<<",\"contexts\":"<<m.chars.size()<<",\"word_prefixes\":"<<m.words.size()<<"}\n";
 }else{
  m.load(argv[2]);std::cout<<std::setprecision(15);
  while(std::getline(std::cin,line)){
   if(std::string(argv[1])=="dist"){
    auto p=m.distribution(line,false),q=m.distribution(line,true);
    std::cout<<"[";for(int a=0;a<m.A;a++){if(a)std::cout<<",";std::cout<<"["<<p[a]<<","<<q[a]<<"]";}std::cout<<"]\n";continue;
   }
   std::string prefix;double longloss=0,wordloss=0;
   std::cout<<"[";
   for(size_t i=0;i<line.size();i++){
    auto p=m.distribution(prefix,false),q=m.distribution(prefix,true);int c=line[i]-97;
    if(i)std::cout<<",";std::cout<<"["<<-std::log2(p[c])<<","<<-std::log2(q[c])<<"]";
    prefix+=line[i];
   }std::cout<<"]\n";
  }
 }
}
