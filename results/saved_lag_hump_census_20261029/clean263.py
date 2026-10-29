import json,datetime
import census263 as C
C.clock('before clean recount')
inputs=C.load();rows=[C.score(*x,fn=C.stream) for x in inputs];C.checkrows(rows,[x[0] for x in inputs]);destination=C.G/'clean';destination.mkdir(exist_ok=True);receipt=C.close(destination/'ROWS.jsonl',rows);C.dump(destination/'TABLES_PRIMARY.json',C.tables(rows)); original=json.loads((C.P/'CLOSED_SEAL.json').read_text());assert receipt==original['rows'];assert C.sha(destination/'TABLES_PRIMARY.json')==original['tables'];C.dump(C.P/'CLEAN_REBUILD.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),rows=receipt,tables=C.sha(destination/'TABLES_PRIMARY.json'),same_bytes=True,n=len(rows)));C.clock('clean recount checkpoint')
