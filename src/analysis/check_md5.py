"""Check that regenerated data files are byte-identical to the released ones (checksums_data.md5)."""
import os as _os; ROOT = _os.environ['REPRO_SRC']
import hashlib
for line in open(ROOT + '/../checksums_data.md5'):
    h, f = line.split()
    got = hashlib.md5(open(ROOT + '/' + f, 'rb').read()).hexdigest()
    print(f'{f:32s} {"identical to the released file" if got == h else "DIFFERS from the released file"} ({got})')
