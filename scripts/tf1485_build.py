"""Apply the text-first arm to the pinned and instrumented synthetic frontier."""
from t38_1480_build import replace


def instrument(source):
    source = replace(source, " struct BeamState{", """ #include "tf1485_arm.h"
 struct BeamState{""")
    source = replace(source, "bool truth=false;int subtree=-1;",
                     "bool truth=false;int subtree=-1;bool text_constrained=false,ordinary_hidden=false;")
    source = replace(source, "  observation_summary();", "  observation_summary();\n  text_stats();")
    source = replace(source, "auto enqueue=[&](int depth,int subtree,FrontierTrace::Offer& event){",
                     "auto enqueue=[&](int depth,int subtree,FrontierTrace::Offer& event,bool text_constrained=false){")
    source = replace(source, "   scored_enqueues+=p.decided>0;", """   const bool ordinary_hidden=p.decided>0;
   if(text_constrained&&!ordinary_hidden)score_first_reads(p);
   scored_enqueues+=p.decided>0;""")
    source = replace(source, "   st->truth=truthcompatible();st->subtree=subtree;",
                     """   st->truth=truthcompatible();st->subtree=subtree;
   st->text_constrained=text_constrained;st->ordinary_hidden=ordinary_hidden;""")
    source = replace(source, "  observer.root(root_offer,elapsed());", """  observer.root(root_offer,elapsed());
  trace_offer(-1,-1,0,root_offer);""")
    source = replace(source, "   if(elapsed()>=cap)throw Stop();if(elapsed()-lastwrite>5)output();",
                     """   if(text_limit&&seen_text.size()>=text_limit){status="TEXT_LIMIT";return;}
   if(elapsed()>=cap)throw Stop();if(elapsed()-lastwrite>5)output();""")
    source = replace(source, "   int bv=prefix_choice();\n   if(bv<0){",
                     """   hidden_expanded+=st->decided>0;
   ordinary_hidden_expanded+=st->ordinary_hidden;
   if(text_trace.is_open())text_trace<<"expand "<<elapsed()<<' '<<st->serial<<' '<<depth<<'\\n';
   if(text_first&&!st->decided&&!first_reads.empty()){
    ++first_branches;
    if(!constrain_first_reads()){
     ++first_empty;++fails;event.terminal=-3;
     FrontierTrace::Offer rejected;rejected.serial=FrontierTrace::Contradiction;
     trace_offer(st->serial,-1,0,rejected);continue;
    }
    const auto& read=least_supported_first_read();
    const auto sites=ranked_first_sites(read);
    const size_t mark=trail.size();
    event.variable=read.cell;event.terminal=-4;
    for(int site:sites){
     if(elapsed()>=cap)throw Stop();
     if(text_limit&&seen_text.size()>=text_limit){status="TEXT_LIMIT";return;}
     const Mask option=Mask(1)<<site;
     ++first_candidates;
     FrontierTrace::Offer offer;
     if(reduce(read.cell,option)&&propagate()){
      ++propagated_children;
      enqueue(depth+1,depth==0?int(subtree_expanded.size()):st->subtree,offer,true);
      if(depth==0)subtree_expanded.push_back(0);
      if(offer.serial>=0&&!offer.decided)throw runtime_error("unscored text-first child");
     }else{offer.serial=FrontierTrace::Contradiction;++first_prunes;++fails;}
     trace_offer(st->serial,read.cell,option,offer);
     undo(mark);
    }
    ++branch_nodes;
    continue;
   }
   int bv=prefix_choice();
   if(bv<0){""")
    source = replace(source, "     event.terminal=1;",
                     "     event.terminal=1;\n     if(audit_toy_keys){audit_complete_keys();continue;}")
    source = replace(source, "    if(ok&&propagate()){++legalchildren;enqueue(depth+1,depth==0?int(subtree_expanded.size()):st->subtree,event.children[arm]);if(depth==0)subtree_expanded.push_back(0);}else{event.children[arm].serial=FrontierTrace::Contradiction;++fails;if(bp<a)activity[bp]+=1.0;}",
                     """    if(ok&&propagate()){++legalchildren;enqueue(depth+1,depth==0?int(subtree_expanded.size()):st->subtree,event.children[arm],st->text_constrained);if(depth==0)subtree_expanded.push_back(0);}else{event.children[arm].serial=FrontierTrace::Contradiction;++fails;if(bp<a)activity[bp]+=1.0;}
    const Mask option=Mask(1)<<y;
    trace_offer(st->serial,bv,arm==0?option:full&~option,event.children[arm]);
    if(text_limit&&seen_text.size()>=text_limit){status="TEXT_LIMIT";return;}""")
    source = replace(source, "  exhaustive=beam_pruned==0;",
                     """  if(text_limit&&seen_text.size()>=text_limit){status="TEXT_LIMIT";return;}
  exhaustive=beam_pruned==0;""")
    source = replace(source, "  if(!ok){status=", "  if(text_first&&ok)add_first_read_decks();\n  if(!ok){status=")
    source = replace(source, ' }else if(arg=="--trace-frontier")', """ }else if(arg=="--text-first")s.text_first=true;
 else if(arg=="--audit-toy-keys")s.audit_toy_keys=true;
 else if(arg=="--text-limit"&&j+1<argc)s.text_limit=stoull(argv[++j]);
 else if(arg=="--text-trace"){
  s.text_trace.open(s.out+".path.tsv");
  if(!s.text_trace)return 3;
  s.text_trace.precision(17);
 }else if(arg=="--trace-frontier")""")
    return replace(source, "  s.run();", """  if(s.text_first&&(s.tracker||s.rowcomplete||s.use_dfs||s.fair||s.shallow_share))
   throw runtime_error("text-first requires the answer-free arm A");
  if(s.audit_toy_keys&&(s.n!=7||s.beam_width||s.entry_certification||!s.keepall))
   throw runtime_error("complete key enumeration is limited to exhaustive toys");
  s.run();""")
