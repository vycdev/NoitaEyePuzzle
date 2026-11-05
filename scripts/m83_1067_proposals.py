"""Locally authored puzzle-source hypotheses; no new cipher machine."""
from m83_1067_common import *
PERSONAS=['heraldic blazon registrar','crystallographic face-index compiler','articulatory phonetics drill author','juggling notation adjudicator']
ROWS=[
 ('BLAZON',0,'NEW','Serial blazons with variable field, charge and attitude','M68 parallel auction lots; different finite heraldic vocabulary and field ordering',1,'KEEP'),
 ('CANTING',0,'NEW','Canting rebus inventory pairing a charge with a spelled name','M68 catalogue forms; explicit wordplay pair source absent',8,'DEFERRED: unbounded names and bilingual puns make a finite menu arbitrary'),
 ('MOTTO',0,'TWIST','Repeated motto followed by different shield descriptions','M68 chorus replies and earlier refrains',10,'DUPLICATE source principle; no fresh test'),
 ('CRYSTAL',1,'NEW','Spelled face indices and axis labels in a specimen worksheet','1012 material/specimen records; finite signed-index grammar differs',4,'KEEP'),
 ('ZONE',1,'NEW','Parallel zone equations with coefficients written as words','912 formula-rich source and1044 count lists; exact signed-axis equations absent',7,'DEFERRED: fewer useful prefixes than retained worksheet'),
 ('SPECIMEN',1,'TWIST','Mineral names and numbered specimen catalogue entries','1012 specimen/layer forms',11,'DUPLICATE generic specimen-list principle'),
 ('ARTIC',2,'NEW','Ordered minimal-pair pronunciation drills','1012 vowel-harmony exercises; explicit English contrast-pair sequences differ',2,'KEEP'),
 ('SPOONER',2,'NEW','Exchange initial sounds of two words and print both forms','Earlier anagram source laws; ordered sound-exchange exercise is scoped new',6,'DEFERRED: many pairs have invalid words without a dictionary source'),
 ('RESPONSE',2,'TWIST','Tutor prompt followed by three spoken replies','M68 chorus replies',12,'DUPLICATE repeated-response form'),
 ('JUGGLE',3,'NEW','Spelled throw-height triples with catch and hand annotations','1044 TENOR count lists; signed/handed cyclic score grammar differs',3,'KEEP'),
 ('PASSING',3,'NEW','Two-person passing call sheet with alternating hand roles','M68 stage directions; explicit paired hand/beat score is scoped new',5,'DEFERRED: retained throw score is cheaper and covers the opening vocabulary'),
 ('COUNTDOWN',3,'TWIST','Repeated spoken countdown separated by a refrain','1044 TENOR and earlier numeric-list/refrain sources',9,'DUPLICATE spelled-count source principle')]

def main():
 clock('stage1_proposals_before');ledger=(ROOT/'notes/IDEAS.md').read_text();notes=[]
 # Named marathon notes are the persona audit, never result-tree discovery.
 for p in sorted((ROOT/'notes').glob('*MARATHON*.md')):
  m=re.search(r'MARATHON(\d+)',p.name)
  if m and 60<=int(m[1])<=82:notes.append(p)
 audit=[]
 for name in PERSONAS:
  matches=[str(p.relative_to(ROOT))for p in notes if name.lower()in p.read_text().lower()]
  assert not matches and name.lower()not in ledger.lower();audit.append(dict(persona=name,exact_hits=matches,ledger_hits=0))
 proposals=[]
 for name,pi,nov,genre,prior,rank,status in ROWS:
  proposals.append(dict(id=name,persona=PERSONAS[pi],novelty=nov,genre=genre,language='English',alphabet='A27',fixed_letters='Equal first24letters of E1 andW1; all other positions free',shape=SHAPE,agreement_fit='Same record header for E1/W1/E2 through24, independent field next; second record family shares20 in E4/W4/E5. E1/W1 equal24, unequal4,equal4,unequal4,equal13 can be repeated field content plus differing fields, conditional on avoiding changed deck sites. This is a source hypothesis, not proof the grammar generates the full ciphertext mask. Bodies use fixed lengths98,102,117,101,136,123,118,119,113 with truncation and disclosed joins.',nearest_prior=prior,menu_size='At most1024 distinct fixed24letter entries for a kept genre',test='Four fresh genre-template plants,16 wrong same-genre cribs each; all729 A4roots. Only passing genres get four pinned nulls before real then same-genre decoys.',rank=rank,status=status))
 write(R/'PROPOSALS1067.json',dict(status='FROZEN_BEFORE_NEW_PLANTS',personas=PERSONAS,persona_audit=audit,prior_notes=[pin(p)for p in notes],ledger=pin(ROOT/'notes/IDEAS.md'),proposals=proposals,total=12,new=8,twists=4,kept=['BLAZON','ARTIC','JUGGLE','CRYSTAL'],new_mechanisms=0,new_shapes=0,roles='Four perspectives of one executor, no subagents',calibration_rule=dict(truths=4,wrong_per_plant=16,aggregate_all_root_dead_min=61,per_plant_dead_min=12,interpretation='At least95% of64 wrong cribs must die across the complete root domain; no plant below12/16. Also report per-root and per-plant rates without tuning.',fresh_draw_replacement=False)))
 clock('stage1_proposals_complete',proposals=12,new=8,twists=4,kept=4)
if __name__=='__main__':main()
