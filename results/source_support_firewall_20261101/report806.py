"""Actual-record finalization, serialization, rendering and parsing."""
import json
LABELS=['FAILED_CONTROL','CONTROL_ORDER_MISSED','INPUT_LIMITED','INCOMPLETE','INSTRUMENT_WEAK','PILOT_TOO_SLOW','HISTORICAL_FAULT','SOURCE_SUPPORT_EQUIVALENCE','PROOF_PARTIAL']

def totals(records):
    return {'fixtures':len(records),'symbols':sum(sum(len(r) for r in f['text']) for f in records),
            'admitted':sum(f['independent']['member'] is True for f in records),
            'zero':sum(f['independent']['member'] is False for f in records),
            'unknown':sum(f['independent']['member'] is None or f['compiled']['member'] is None for f in records),
            'variables':sum(f['compiled']['variables'] for f in records),
            'constraints':sum(f['compiled']['constraints'] for f in records),
            'source_false_admissions':sum(f['fixed_only']['member'] is True for f in records)}

def finalize(payload):
    actual=totals(payload['records'])
    if payload.get('claimed',actual)!=actual:raise ValueError('lost/false actual counts')
    requested=payload['label'];assert requested in LABELS
    if 'control_results' in payload:
        detected=any(row['expected']!=row['actual'] for row in payload['control_results'])
        assert requested==('FAILED_CONTROL' if detected else 'SOURCE_SUPPORT_EQUIVALENCE')
    if actual['unknown'] and requested in ('SOURCE_SUPPORT_EQUIVALENCE','HISTORICAL_FAULT'):
        raise ValueError('UNKNOWN cannot be promoted')
    return {'label':requested,'totals':actual,'local':payload['local'],'control_results':payload.get('control_results',[]),'rows':[
        {'id':f['id'],'expected':f['expected'],'independent':f['independent']['member'],'minimum':f['minimum']['member'],
         'compiled':f['compiled']['member'],'fixed_only':f['fixed_only']['member'],'probability_positive':f['probability_positive'],
         'variables':f['compiled']['variables'],'constraints':f['compiled']['constraints']}
        for f in payload['records']]}

def render(final):
    out=['Label: '+final['label']]
    out+=['Count '+k+': '+str(v) for k,v in sorted(final['totals'].items())]
    out+=['Local '+k+': '+str(v) for k,v in sorted(final['local'].get('counts',{}).items())]
    out+=['Control: '+json.dumps(row,sort_keys=True,separators=(',',':')) for row in final['control_results']]
    keys=['id','expected','independent','minimum','compiled','fixed_only','probability_positive','variables','constraints']
    out+=['| '+' | '.join(keys)+' |','| '+' | '.join('---' for k in keys)+' |']
    for row in final['rows']:out.append('| '+' | '.join(json.dumps(row[k],separators=(',',':')) for k in keys)+' |')
    return '\n'.join(out)+'\n'

def parse(text):
    lines=text.splitlines(); label=lines[0].removeprefix('Label: ')
    assert label in LABELS
    counts={};local={};rows=[];controls=[];keys=None
    for line in lines[1:]:
        if line.startswith('Count '):
            k,v=line[6:].split(': ');counts[k]=int(v)
        elif line.startswith('Local '):
            k,v=line[6:].split(': ');local[k]=int(v)
        elif line.startswith('Control: '):controls.append(json.loads(line[9:]))
        elif line.startswith('| '):
            fields=[v.strip() for v in line.strip('|').split('|')]
            if keys is None:keys=fields
            elif fields[0]=='---':continue
            else:rows.append(dict(zip(keys,map(json.loads,fields))))
    return {'label':label,'totals':counts,'local_counts':local,'control_results':controls,'rows':rows}
