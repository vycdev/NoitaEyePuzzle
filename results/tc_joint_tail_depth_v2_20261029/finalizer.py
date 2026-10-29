"""One final receipt constructor, rehearsed before any binding seal."""
def finalize(capability, primary=None, secondaries=None, **extra):
    if not capability:
        assert primary is None and secondaries is None
        return dict(status='STOP_CAPABILITY_FAIL',Eye_evaluated=False,
                    primary=None,secondaries=None,driving_coordinates=None,
                    knob_direction=None,**extra)
    assert primary is not None
    p=primary['p']
    assert 0<p<=1 and primary['numerator']/primary['denominator']==p
    reading='MISFIT' if p<.01 else 'COMPATIBLE' if p>.10 else 'INCONCLUSIVE'
    return dict(status=reading,Eye_evaluated=True,primary=primary,
                secondaries=secondaries,**extra)
