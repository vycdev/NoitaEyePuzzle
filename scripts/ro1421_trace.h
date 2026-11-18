// Included inside Solver after the queue comparator. These logs do not choose nodes.
bool ro_diagnose=false, ro_path=false;
ofstream ro_events;
vector<shared_ptr<BeamState>> ro_siblings;

void ro_open(){
 if(!ro_path&&!ro_diagnose)return;
 if(ro_diagnose&&!tracker)throw runtime_error("diagnosis requires the revealed practice tracker");
 ro_events.open(out+".order.tsv");
 if(!ro_events)throw runtime_error("cannot open order log");
 ro_events.precision(17);
 if(!ro_diagnose)return;
 ofstream labels(out+".labels");
 const char* hex="0123456789abcdef";
 for(size_t cell=0;cell<truthvals.size();++cell){
  string key=to_string(cell)+":"+to_string(truthvals[cell]);
  unsigned char digest[CC_SHA256_DIGEST_LENGTH];
  CC_SHA256(key.data(),CC_LONG(key.size()),digest);
  for(auto c:digest)labels<<hex[c>>4]<<hex[c&15];
  labels<<'\n';
 }
}

void ro_add(const shared_ptr<BeamState>& node,int64_t parent,int cell,Mask allowed,
            double language,double progress){
 if(ro_path||ro_diagnose)
  ro_events<<"E\t"<<node->serial<<'\t'<<parent<<'\t'<<cell<<'\t'<<allowed<<'\t'
           <<node->depth<<'\n';
 if(!ro_diagnose||!current_true)return;
 ro_siblings.push_back(node);
 ro_events<<"Q\t"<<node->serial<<'\t'<<node->depth<<'\t'<<node->priority<<'\t'
          <<language<<'\t'<<progress<<'\t'<<node->decided<<'\t'<<node->truth<<'\n';
}

void ro_family(){
 if(!ro_diagnose||!current_true)return;
 sort(ro_siblings.rbegin(),ro_siblings.rend(),BeamLess{});
 for(size_t i=0;i<ro_siblings.size();++i)if(ro_siblings[i]->truth)
  ro_events<<"S\t"<<ro_siblings[i]->serial<<'\t'<<(i+1)<<'\t'<<ro_siblings.size()<<'\n';
 ro_siblings.clear();
}

void ro_visit(const BeamState& node,int rank){
 if(ro_path||ro_diagnose)
  ro_events<<"X\t"<<node.serial<<'\t'<<node.depth;
 if(ro_diagnose)
  ro_events<<'\t'<<rank<<'\t'<<node.priority<<'\t'<<node.decided<<'\t'<<node.truth;
 if(ro_path||ro_diagnose)ro_events<<'\n';
}

void ro_evict(const BeamState& node){
 if(ro_path||ro_diagnose)ro_events<<"D\t"<<node.serial<<'\n';
}
