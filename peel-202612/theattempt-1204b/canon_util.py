#!/usr/bin/env python3
"""canon_util.py -- batch canonical forms via the desk3 C core (mode C)."""
import os, struct, subprocess, tempfile

CORE = 'C:/Users/user/shop4/data/theattempt-1204/desk3_core.exe'
WORK = 'C:/Users/user/shop4/data/theattempt-1204b'


def canon_batch(posets, n, tag='tmp'):
    """posets: list of down-mask tuples of length n.  Returns list of tuples."""
    if not posets:
        return []
    path = os.path.join(WORK, f'canon-{tag}-n{n}.bin')
    with open(path, 'wb') as f:
        for P in posets:
            assert len(P) == n, (len(P), n)
            f.write(struct.pack(f'<{n}H', *P))
    r = subprocess.run([CORE, path, str(n), '0', str(len(posets)), 'C'],
                       capture_output=True, text=True)
    lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
    assert len(lines) == len(posets), (len(lines), len(posets), r.stderr[:200])
    return [tuple(int(x) for x in ln.split()) for ln in lines]
