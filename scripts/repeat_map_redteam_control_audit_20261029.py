"""Synthetic saved-control audit; no added statistical draws or Eye input reads."""
import json
from repeat_map_redteam_rebuild_20261029 import OUT,checkpoint

def run():
    checkpoint('3_control_content_audit_before')
    packets=[];body_count=0;repeated_bodies=0;duplicate_starts=0;extra_planted_occurrences=0
    for line in (OUT/'generated/main_packets.jsonl').read_text().splitlines():
        q=json.loads(line)
        if q['variant']!='control':continue
        total=0
        for i,body in enumerate(q['pt']):
            seen={};duplicates=0
            for start in range(len(body)-23):
                pattern=tuple(body[start:start+24]);duplicates+=pattern in seen;seen[pattern]=start
            body_count+=1;repeated_bodies+=duplicates>0;duplicate_starts+=duplicates;total+=duplicates
            for event in [e for e in q['events'] if e['body']==i]:
                tokens=event['tokens'];occurrences=sum(body[t:t+len(tokens)]==tokens for t in range(len(body)-len(tokens)+1))
                assert occurrences>=1
                extra_planted_occurrences+=occurrences-1
        packets.append({'trial':q['trial'],'any_exact_internal_span24_repeat':bool(total),'duplicate_24_window_starts':total})
    result={'packets':len(packets),'bodies':body_count,'bodies_with_any_exact_repeated_plaintext_span24':repeated_bodies,'duplicate_24_window_starts':duplicate_starts,
            'additional_occurrences_of_planted_motif_beyond_the_single_declared_copy':extra_planted_occurrences,'rows':packets,
            'qualification':'post-production deterministic audit of the fixed controls, no removal or replacement; positive self-lags of any size and overlapping windows included; no assertion about shorter prose repetitions'}
    (OUT/'CONTROL_CONTENT_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
    checkpoint('3_control_content_audit_after');print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
if __name__=='__main__':run()
