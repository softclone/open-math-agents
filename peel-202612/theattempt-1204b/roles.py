#!/usr/bin/env python3
"""roles.py -- classify the inserted element z in a block-chain census child."""
from delib import bits, up_masks


def role_in_bc(Q, z):
    """Return ('B1'|'p'|'q'|'free'|'?', inc_set).  Q a block chain, z its label."""
    n = len(Q)
    up = up_masks(Q, n)
    D, U = Q[z], up[z]
    others = set(range(n)) - {z}
    inc = {x for x in others if not ((D >> x) & 1 or (U >> x) & 1)}
    if not inc:
        return 'B1', inc
    if len(inc) == 2:
        a, b = sorted(inc)
        if ((Q[a] >> b) & 1) or ((Q[b] >> a) & 1):
            return 'free', inc
        return '?2', inc
    if len(inc) == 1:
        r = next(iter(inc))
        # chain partner c: the element comparable to z that is incomparable to r
        for c in others:
            if c == r:
                continue
            if ((D >> c) & 1) or ((U >> c) & 1):
                if not ((Q[c] >> r) & 1 or (Q[r] >> c) & 1):
                    # c above z -> z=p ; c below z -> z=q
                    return ('p' if (U >> c) & 1 else 'q'), inc
        return '?1', inc
    return '?%d' % len(inc), inc
