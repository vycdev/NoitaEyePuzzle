"""Correct publisher language metadata without changing any frozen packet."""
from ac1217_common import *
import urllib.request,html,unicodedata
from ac1217_stage0 import norm

def main():
 clock('language_audit_correction');src=read(R/'SOURCES1217.json');audit=[];valid=[];invalid=[]
 for b in src['books']:
  if b['language']!='FI':continue
  text=(ROOT/b['body']['path']).read_text().lower();words=collections.Counter(re.findall('[a-zåäö]+',text));counts={w:words[w]for w in('ja','että','och','det')};ok=words['ja']>words['och'] and words['että']>0
  audit.append(dict(book=b['book'],publisher_language='FI',Finnish_connectives_dominate=ok,counts=counts,role=b['role']))
  (valid if ok else invalid).append(b['book'])
 assert invalid==['RB:finlsk'];old=read(G/'reservation_audit.json');strings=set(old['strings']);titles=set(old['titles']);new=None
 for work in ['hskaukain','jalkamatko','kirjjoukko','sankarit','hnmatkani']:
  if 'RB:'+work in strings:continue
  disk('fetch_correct_FI:'+work)
  try:
   url='https://runeberg.org/'+work+'/';ip=G/f'books/{work}.index.html';raw=G/f'books/{work}.raw.txt';body=G/f'books/{work}.body.txt';ip.write_bytes(urllib.request.urlopen(url,timeout=20).read());idx=ip.read_text();title=html.unescape(re.search('<title>(.*?)</title>',idx,re.S)[1]);assert norm(title)not in titles
   raw.write_bytes(urllib.request.urlopen('https://runeberg.org/download.pl?mode=ocrtext&work='+work,timeout=20).read());text=raw.read_text();body.write_text(html.unescape(re.sub('<[^>]+>',' ',text)));words=collections.Counter(re.findall('[a-zåäö]+',body.read_text().lower()));assert words['ja']>words['och']and words['että']>0 and len(text)>20000
   new=dict(book='RB:'+work,language='FI',role='postfreeze_unused_reservation',title=title,url=url,index=pin(ip),raw=pin(raw),body=pin(body),counts={w:words[w]for w in('ja','että','och','det')});break
  except Exception as e:event('SOURCE_CORRECTION1217',dict(work=work,error=repr(e)))
 assert new is not None,'GENUINE_FRESH_FINNISH_SOURCE_UNAVAILABLE'
 dump('RESERVATIONS_SUPPLEMENT1217',dict(utc=utc(),books=[new],audited_against=pin(G/'reservation_audit.json'),disjoint_work_and_title=True,no_plants_generated=True,never_used_for_any_run=True))
 dump('SOURCE_LANGUAGE_AUDIT1217',dict(utc=utc(),rows=audit,mislabelled_book='RB:finlsk',actual_language='SV',cause='Publisher HTML lang=fi metadata is incorrect for this Swedish work; initial validation trusted it.',valid_FI_initial=len(valid),supplement=new,valid_FI_total=len(valid)+1,EN=10,protocol_deviation='Stage0 ten-Finnish-work requirement was satisfied late, afterStage4, not at its initial checkpoint. Original pinned source/reservation files and every sealed packet stay unchanged. No fresh/regraded claim for affected contrast language.',affected='One of four design-legal contrast packets per retained host is Swedish, not Finnish. All still have legal full keys, correct framing and S2copies; their positive-control role remains valid. No panel, pilot or gate source was affected.',invalid_for_future_FI=[invalid[0]],no_experiment_repeated=True))
 checkpoint('source audit corrects publisher language error adds tenth verified Finnish work without packet changes')
if __name__=='__main__':main()
