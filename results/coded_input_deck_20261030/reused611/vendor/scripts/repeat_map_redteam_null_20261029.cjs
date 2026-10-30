'use strict';
// Stage2 only: historical sampler and optimized detectors, fresh chain seeds.
const fs=require('fs'),path=require('path');
const R=require('./related_text_models_20261025.cjs');
const D=require('./isomorph_selection_matched_20261028.cjs');
const X=require('./repeat_map_20261029.cjs');
const K=require('./selection_matched_families_null_20261028.cjs');
const OUT=path.resolve(__dirname,'../results/repeat_map_redteam_20261029'),GEN=OUT+'/generated';
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
function clock(stage){const b=read(OUT+'/CLOCK_BASE.json'),s=(Date.now()-Date.parse(b.start_utc))/1000;R.assert(s<10800,'hard awake cap');fs.appendFileSync(OUT+'/CLOCK.jsonl',JSON.stringify({stage,utc:new Date().toISOString(),awake_seconds:s})+'\n');}
function run(){
 const phase=process.argv[2],cfg=read(GEN+'/'+phase+'_config.json'),S=read(GEN+'/NULL_INPUT.json'),starts=read(GEN+'/NULL_STARTS.json'),t0=Date.now(),fd=fs.openSync(GEN+'/'+phase+'_trace.jsonl','wx'),chains=[];
 clock('2_'+phase+'_before_sampling');
 for(let chain=0;chain<cfg.chains;chain++){
  const rng=R.A.rng(202610290201+cfg.seed_offset+chain*1000003),sampler=new K.Sampler(S,starts.allowed,starts.starts[chain],rng);
  sampler.advance(cfg.burn);
  for(let draw=0;draw<cfg.draws;draw++){
   if(draw%128===0){R.assert((Date.now()-t0)/1000<cfg.budget_seconds,'null phase cap');clock('2_'+phase+'_c'+chain+'_d'+draw);if(draw%512===0)console.log(JSON.stringify({phase,chain,draw,seconds:(Date.now()-t0)/1000}));}
   sampler.advance(cfg.thin);const q=sampler.draw(),H=D.detect(q.S).canonical,g=X.graph(q.S.map(s=>s.length),H),hits=X.selfDetect(q.S);let notFully=0,wholly=0;
   for(const h of hits){const z=X.implied(h,g);notFully+=!z.fully_implied;wholly+=z.implied_positions===0;}
   fs.writeSync(fd,JSON.stringify({chain,draw,not_fully_linked_count:notFully,wholly_unlinked_count:wholly,total_self:hits.length,changed_positions:q.changed,attempts:q.attempts,cross_passages:H.length})+'\n');
  }
  chains.push({chain,proposals:sampler.proposals,accepted:sampler.accepted,acceptance:sampler.accepted/sampler.proposals,start:starts.starts[chain],end:sampler.P.slice()});
 }
 fs.closeSync(fd);const result={phase,config:cfg,N:cfg.chains*cfg.draws,seconds:(Date.now()-t0)/1000,chains,all_retained_packet_counts_openings_no_doubles_common_block_checks:true};
 fs.writeFileSync(OUT+'/NULL_'+phase.toUpperCase()+'_COMPLETION.json',JSON.stringify(result,null,2)+'\n');clock('2_'+phase+'_after_sampling');console.log(JSON.stringify({phase,N:result.N,seconds:result.seconds}));
}
if(require.main===module)run();module.exports={clock};
