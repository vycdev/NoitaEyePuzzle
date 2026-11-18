"""Instrument the unchanged 1399 search and measure its exclusive phase times."""
from pathlib import Path


def profile_sources(work):
    source = Path('scripts/nm1399_decode.cpp').read_text()
    index = Path('scripts/sf1397_index.h').read_text()
    source = source.replace('#include "sf1397_index.h"', '''
struct PhaseProfile {
 uint64_t times[5]{}, calls[5]{};
 uint64_t start = clock_gettime_nsec_np(CLOCK_UPTIME_RAW);
 ~PhaseProfile(){
  std::cerr << "PROFILE " << clock_gettime_nsec_np(CLOCK_UPTIME_RAW)-start;
  for(int p=0;p<5;++p)std::cerr<<' '<<times[p]<<' '<<calls[p];
  std::cerr<<'\\n';
 }
} phase_profile;
struct Phase {
 int id;
 uint64_t start=clock_gettime_nsec_np(CLOCK_UPTIME_RAW);
 explicit Phase(int id):id(id){}
 ~Phase(){phase_profile.times[id]+=clock_gettime_nsec_np(CLOCK_UPTIME_RAW)-start;++phase_profile.calls[id];}
};
#include "profile_index.h"
''')
    index = index.replace('void sync(int x,const Mask* domains) {',
                          'void sync(int x,const Mask* domains) { Phase measure(0);')
    source = source.replace('return false;\n  // Singleton and inverse-singleton',
                            'return false;\n  Phase measure(1);\n  // Singleton and inverse-singleton')
    source = source.replace('void undo(size_t t){', 'void undo(size_t t){Phase measure(2);')
    source = source.replace('st->domains=d;', '{Phase measure(3);st->domains=d;}')
    source = source.replace('c,bool ci){', 'c,bool ci){Phase measure(4);')
    (work / 'profile.cpp').write_text(source)
    (work / 'profile_index.h').write_text(index)
    records = Path('generated/nm1399/inputs/en_all_top9_600.txt').read_text().splitlines()
    header = records[0].split()
    header[3] = '120'
    records[0] = ' '.join(header)
    (work / 'inputs/profile.txt').write_text('\n'.join(records) + '\n')


if __name__ == '__main__':
    profile_sources(Path('generated/mv1401'))


def candidate_source(work, source_path):
    source = source_path.read_text()
    profile = (work / 'profile.cpp').read_text().split('struct PhaseProfile {', 1)[1]
    profile = 'struct PhaseProfile {' + profile.split('#include "profile_index.h"', 1)[0]
    source = source.replace('#include "mv1401_moves.h"', profile + '#include "mv1401_moves.h"')
    source = source.replace('bool legalfilter(int p){', 'bool legalfilter(int p){Phase measure(0);')
    source = source.replace('if(p<a)return legalfilter(p);', 'if(p<a)return legalfilter(p);\n  Phase measure(1);')
    source = source.replace('void undo(size_t t){', 'void undo(size_t t){Phase measure(2);')
    source = source.replace('st->domains=d;', '{Phase measure(3);st->domains=d;}')
    source = source.replace('c,bool ci){', 'c,bool ci){Phase measure(4);')
    (work / 'candidate_profile.cpp').write_text(source)
