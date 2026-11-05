from ec1075_common import *
def main():
 write(R/'STAGE3_IMPLEMENTATION_PIN1075.json',dict(before_any_stage3_plant=True,files=[pin(ROOT/'scripts/ec1075_campaign.py'),pin(ROOT/'scripts/ec1075_qualify.py'),pin(ROOT/'scripts/ec1075_run.py'),pin(ROOT/'scripts/ec1075_draw.cpp'),pin(G/'ec1075_engine'),pin(G/'ec1075_draw')],exception_handling_only='Any incomplete nominal synthetic pricing makes an unsubmitted draft. Report actual timeout lower bound, including global-budget shortening; never assert a complete price or domain exclusion. Whole finite model, sampler, selector, seeds, source law, nulls and owner rule are unchanged from pre-plantFREEZE1075.'))
 clock('before_stage3_implementation_pin');checkpoint('pin nominal price-cap handling before any nominal-domain plants')
if __name__=='__main__':main()
