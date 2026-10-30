import datetime,hashlib,itertools,json,pathlib,sys
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P));import oracle,instrument,full_route_512 as F
source=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/single_register_commutation_20261030')
freeze=json.loads((P/'CONTINUATION_FREEZE.json').read_text())
for name,digest in freeze['source_sha256'].items():assert hashlib.sha256((P/name).read_bytes()).hexdigest()==digest,name
rebuild=json.loads((P/'FULL_ROUTE_REBUILD.json').read_text());sealed=json.loads((P/'CONTINUATION_CERTIFICATE.json').read_text());assert rebuild['s3_certificate']==sealed==F.certificate()
summary=json.loads((P/'CONTINUATION_SUMMARY.json').read_text());assert rebuild['summary']==summary
assert (P/'NUMERICAL_REPORT.txt').read_text()==rebuild['numerical_prose'];assert rebuild['numerical_prose']==F.prose(json.loads((P/'CONTINUATION_CENSUS.json').read_text()),rebuild['comparisons'],sealed)
assert hashlib.sha256((P/'CONTINUATION_INDEPENDENT_REPORT.txt').read_bytes()).hexdigest()==json.loads((P/'CONTINUATION_REPORT_SEAL.json').read_text())['report_sha256']
for name,expected in json.loads((P/'CONTINUATION_SEAL.json').read_text())['files'].items():
 paths={'rows.json':'CONTINUATION_CENSUS.json','summary.json':'CONTINUATION_SUMMARY.json','certificate.json':'CONTINUATION_CERTIFICATE.json'}
 assert hashlib.sha256((P/paths[name]).read_bytes()).hexdigest()==expected
fork=json.loads((source/'CROSS_INPUT_FORK.json').read_text());assert set(map(tuple,fork['output_group']))==set(map(tuple,sealed['maps']));assert (fork['states'],fork['outputs'],fork['inputs'],fork['generated_group_order'],fork['group_noncommuting_unordered_pairs'],fork['guaranteed_ordered_pairs'],fork['one_tick_state_merges'])==(6,5,3,6,9,36,0)
supp=json.loads((source/'SUPPLEMENT.json').read_text());rep=supp['smallest_generated_S3']['representative'];b,t=rep['bank'],rep['transition'];v=oracle.analyze(b,t,6);assert v==(1,1,1,1,0,0,6);lifts=sum(bool(instrument.lift(b,t,p)) for p in itertools.permutations(range(6)));assert lifts==2==rep['group_maps_with_global_lift']
assert all(x['rejected'] for x in rebuild['semantic_mutations']);assert not rebuild['comparisons']['differences']
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','frozen_source_hashes':len(freeze['source_sha256']),'sealed_continuation_files':3,'numerical_prose_rebuilt':True,'sealed_certificate_matches_rebuild':True,'producer_fork_invariants_match':True,'producer_disconnected_s3_group_order':v[-1],'producer_disconnected_s3_global_lifts':lifts,'semantic_mutations_rejected':len(rebuild['semantic_mutations']),'cells':rebuild['cells']}
(P/'CONTINUATION_VERIFY.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
