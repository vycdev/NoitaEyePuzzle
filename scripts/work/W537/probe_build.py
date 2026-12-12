"""Only the number of cells changes for native truncated probes."""
import native
from build import WORK, RESULTS
from ft1578_runtime import environment,pin,write,verify,read
environment(WORK/'tmp')
base=WORK/'build'
dest=WORK/'short'
dest.mkdir(exist_ok=True)
original=base/'br2061_reader.cpp'
verify(read(RESULTS/'native_build.json')['verified_source'],original)
src=dest/original.name
src.write_text(native.edit(original.read_text(),'Cells = 1027','Cells = 216'))
binary=dest/'br2061-v1'
native.command(*native.FLAGS,'-I',base,src,'-o',binary)
for name in ['en.lm','fi.lm','em2064-v1.dylib']:
    (dest/name).symlink_to('../build/'+name)
write(RESULTS/'short_build.json',dict(source=pin(src),exe=pin(binary)))
