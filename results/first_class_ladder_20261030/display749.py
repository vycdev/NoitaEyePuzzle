"""Late descriptive display: unstarted cells are visibly NOT_RUN, never zero outcomes."""
def install(f):
    oldrender=f.render;oldtables=f.descriptive_tables
    def render(rows,ledger):
        text=oldrender(rows,ledger);lines=text.splitlines()
        for cell in ['EYE','D1','D2','A4S4','M3S4','D3','N13']:
            rs=[r for r in rows if r['cell']==cell]
            if rs and all(r['status']=='NOT_RUN' for r in rs):
                for i,line in enumerate(lines):
                    if line.startswith('|'+cell+'|'):
                        lines[i]=f'|{cell}|NOT_RUN ({len(rs)} scheduled)|{sorted(set(r["L"] for r in rs))}|—|—|—|—|'
        return '\n'.join(lines)+'\n'
    def tables(rows):
        out=oldtables(rows)
        for r in out:r['measurement_status']='NOT_RUN' if r['packets']==0 else 'MEASURED'
        return out
    f.render=render;f.descriptive_tables=tables
