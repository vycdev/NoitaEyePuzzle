// Exact secondary optimization of the output-word relaxation.
// At F_late=1 all lag1..16 matches vanish. Enumerate ALL Bell(9)=21147
// same-clock collision partitions. Maximize late count at every clock.
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>
using P=std::array<int,9>;
std::vector<P> partitions;
void generate(P p,int at,int maximum){
 if(at==9){partitions.push_back(p);return;}
 for(int c=0;c<=maximum+1;c++){p[at]=c;generate(p,at+1,std::max(maximum,c));}
}
int main(){
 generate(P{},1,0);
 if(partitions.size()!=21147)throw std::runtime_error("Bell9");
 int prefix[36]={24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20};
 int lengths[9]={98,102,117,101,136,123,118,119,113};
 int d[9][9]={};int at=0;for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)d[i][j]=d[j][i]=prefix[at++];
 std::vector<P> best;std::vector<int> rewards;uint64_t tested=0;int total=0;
 for(int t=0;t<136;t++){
  int optimum=-1,classes=100;P chosen{};
  for(P p:partitions){
   bool valid=true;int reward=0,nclass=0;tested++;
   for(int i=0;i<9;i++)nclass=std::max(nclass,p[i]+1);
   for(int i=0;i<9&&valid;i++)for(int j=i+1;j<9;j++){
    if(t>=lengths[i]||t>=lengths[j])continue;
    bool equal=p[i]==p[j];int lag=t-d[i][j];
    if(lag<0&&!equal){valid=false;break;}
    if(0<=lag&&lag<=16&&equal){valid=false;break;}
    if(17<=lag&&lag<=32&&equal)reward++;
   }
   if(valid&&(reward>optimum||(reward==optimum&&nclass<classes))){optimum=reward;classes=nclass;chosen=p;}
  }
  if(optimum<0)throw std::runtime_error("no partition");
  rewards.push_back(optimum);best.push_back(chosen);total+=optimum;
 }
 std::cout<<"{\"status\":\"EXACT_PARTITION_RELAXATION\",\"Bell9\":21147,\"partitions_tested\":"<<tested<<",\"optimal_late_count_at_F1\":"<<total<<",\"per_clock_maximum\":[";
 for(int t=0;t<136;t++)std::cout<<(t?",":"")<<rewards[t];
 std::cout<<"],\"words\":[";
 for(int i=0;i<9;i++){if(i)std::cout<<',';std::cout<<'[';
  for(int t=0;t<lengths[i];t++)std::cout<<(t?",":"")<<best[t][i]+9*(t%2);
  std::cout<<']';}
 std::cout<<"]}\n";
}
