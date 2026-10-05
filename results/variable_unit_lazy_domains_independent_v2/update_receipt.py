import json
root='results/variable_unit_lazy_domains_independent_v2/'
with open(root+'audit_results.json',encoding='utf-8') as f: x=json.load(f)
x['solver_sha256']='f6e712b83c0971d190429dabf4e990e1ab06005066aee25e15cd48b062e4b153'
x['scope_limits']='Synthetic only; no Eye data, corpus, or private fixture inputs. Results cover bounded fixtures and do not establish full-source completeness or performance.'
with open(root+'result.json','w',encoding='utf-8',newline='\n') as f: json.dump(x,f,indent=2); f.write('\n')
with open(root+'completion.json',encoding='utf-8') as f: c=json.load(f)
c['results_path']=root+'result.json'
with open(root+'completion.json','w',encoding='utf-8',newline='\n') as f: json.dump(c,f,indent=2); f.write('\n')
