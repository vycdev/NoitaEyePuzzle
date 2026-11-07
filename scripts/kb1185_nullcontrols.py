from kb1185_nulls import *
def main():
 clock('null_controls_before');rows=[]
 for i,row in enumerate(read(R/'DEV_INPUT_SEAL1185.json')['rows']):
  ct=read(ROOT/row['input']['path'])['ciphertext'];seed=1185150000+i;o=parent_null(ct,seed);assert o['status']=='PASS' and all(o['certificate']['checks'].values());assert parent_null(ct,seed)==o;p=G/f'inputs/dev_null_{i}.json';write(p,o);rows.append(dict(seed=seed,host=row['host'],parent=row['input'],input=pin(p),certificate=o['certificate']))
 write(R/'SYNTHETIC_NULL_CONTROLS1185.json',dict(status='PASS',rows=rows,scope='Exact copy/border/mask/histogram/no-double/nonrenaming checks and seed replay; no readability or family-exclusion claim.'))
 clock('null_controls_complete')
if __name__=='__main__':main()
