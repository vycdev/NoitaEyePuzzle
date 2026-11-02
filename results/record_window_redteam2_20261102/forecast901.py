from common901 import *
from scipy.stats import binom

def run(status='FROZEN_BEFORE_UNTOUCHED_ENCRYPTION'):
 clock('STAGE3_FORECAST_BEFORE');t=time.monotonic();rates={'HDR_I':{'en':46/1024,'fi':10/1024},'HDR_K':{'en':32/1024,'fi':20/1024},'DRF_I':{'en':21/1024,'fi':14/1024}};maps={'HDR_I':{'en':203/1024,'fi':78/1024},'HDR_K':{'en':196/1024,'fi':87/1024},'DRF_I':{'en':198/1024,'fi':68/1024}}
 alloc={'U1':{'HDR_I':4096,'DRF_I':4096,'HDR_K':2048},'U2':{'HDR_I':2048,'HDR_K':2048},'U3':{'HDR_I':2048,'HDR_K':1024}};cells={}
 for book,cols in alloc.items():
  lang='fi'if book=='U3'else'en'
  for cell,n in cols.items():
   machine='K_N1'if cell=='HDR_K'else'I_ARC';f=max(.02,.5*maps[cell][lang]*({'I_ARC':168,'K_N1':135}[machine]/512));k=math.ceil(n*f);p=rates[cell][lang]
   cells[book+'/'+cell]=dict(book=book,language=lang,cell=cell,n=n,forecast_joint=p,forecast_MAPW=maps[cell][lang],forecast_floor=f,minimum_successes=k,reach_power=float(binom.sf(k-1,n,p)),paired_and_floor_power_if_zero_null=float(binom.sf(max(k,7)-1,n,p)),off_boundary_drift_alternative=.0137,probability_pass_at_drift=float(binom.sf(k-1,n,.0137)),power_to_reject_drift=float(binom.cdf(k-1,n,.0137)),floor2_percent_sensitivity=dict(minimum_successes=math.ceil(n*.02),reach_power=float(binom.sf(math.ceil(n*.02)-1,n,p)),probability_pass_at_drift=float(binom.sf(math.ceil(n*.02)-1,n,.0137))),Finnish_report_only=lang=='fi'and p<f,graded=cell!='DRF_I'and lang=='en')
 save('FORECAST.json',dict(status=status,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_any_untouched_encryption=True,cells=cells,per_language_priors='894 study language rates, not untouched rates; DRF894 untouched1.37% is off-boundary alternative',power_scope='Exact binomial floor reach conditional on forecast MAPW; realized floors recomputed per book. Paired power additionally assumes zero null hits; no packet-independence claim within source slots.',cuts=[],cut_order=['HDR_K U2 to1024','U3 HDR_I to1024 (HDR_K already1024)','DRF_I U1 to2048'],power_lost_by_cuts=0,Finnish_scope='U3 untouched Finnish report-only: both per-language prior forecasts lie below their2% floors.',machine_seconds=charge('forecast',t)))
 clock('STAGE3_FORECAST_CHECKPOINT',status=status)
if __name__=='__main__':run()
