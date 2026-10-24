"""Sequential calibrated legacy-family sweep."""
import dictionary_legacy_families as legacy
for name in legacy.NAMES:
 if (legacy.OUT/('RESULT_'+name+'.json')).exists():continue
 print('FAMILY '+name,flush=True)
 legacy.run(name)
