// Batch adapter for the same counter, one process; no child workers.
#define main redteam_counter_single_main
#include "redteam_counter_20261029.cpp"
#undef main
#include <sstream>
int main(){
 int packets;double deadline; if(!(cin>>packets>>deadline))return 2;
 for(int k=0;k<packets;k++){
  string cell;int trial,passages,extras,offsets;double detector_seconds;
  if(!(cin>>cell>>trial>>passages>>extras>>offsets>>detector_seconds))return 2;
  double now=chrono::duration<double>(chrono::system_clock::now().time_since_epoch()).count();double left=deadline-now-1;
  if(left<=0)break;
  edges.clear();ranks.clear();adj.clear();bodies.clear();closures=offyes=offno=timedyes=timedno=ge24=visits=relations=opportunities=0;
  string cap=to_string(min(600.,left));char arg0[]="counter",arg2[]="2000000000",arg3[]="8";char*argv[]={arg0,cap.data(),arg2,arg3};
  ostringstream record;auto*old=cout.rdbuf(record.rdbuf());int status=redteam_counter_single_main(4,argv);cout.rdbuf(old);
  string r=record.str();if(!r.empty()&&r.back()=='\n')r.pop_back();
  if(r.empty())return status;
  cout<<"{\"cell\":\""<<cell<<"\",\"law\":\"cycle83_anchor_site\",\"dose\":"<<(cell.back()-'0')<<",\"trial\":"<<trial<<",\"passages\":"<<passages<<",\"extras\":"<<extras<<",\"max_offsets\":"<<offsets<<",\"detector_seconds\":"<<detector_seconds<<",\"counter\":"<<r<<"}"<<endl;
 }
}
