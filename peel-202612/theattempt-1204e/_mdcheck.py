import sys

BS = chr(92)   # backslash

def cells(ln):
    parts = []; cur = ''; i = 0
    while i < len(ln):
        c = ln[i]
        if c == BS and i + 1 < len(ln):
            cur += c + ln[i+1]; i += 2; continue
        if c == '|':
            parts.append(cur); cur = ''; i += 1; continue
        cur += c; i += 1
    parts.append(cur)
    return parts

path = sys.argv[1]
lines = open(path, encoding='utf-8').read().split('\n')
blocks = []; cur = []
for ln in lines:
    if ln.startswith('|'):
        cur.append(ln)
    else:
        if cur: blocks.append(cur); cur = []
if cur: blocks.append(cur)
bad = 0
for b in blocks:
    counts = {len(cells(ln)) for ln in b}
    if len(counts) > 1:
        bad += 1
        print('INCONSISTENT BLOCK:', b[0][:80])
        for ln in b[:6]:
            print('   n=%d' % len(cells(ln)), ln[:110])
print('table blocks:', len(blocks), 'inconsistent:', bad)
