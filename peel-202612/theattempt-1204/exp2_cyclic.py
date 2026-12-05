#!/usr/bin/env python3
"""Experiment 2 (T3): the natural width-3 candidate fails.

The cyclic poset: three pairwise incomparable x,y,z, each made "late" by a
private predecessor (w1<y, w2<z, w3<x).  If a width-3 tight poset existed this
is what it would have to look like, so compute its profile.
"""
import sys
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import desk2_lib as L


def show(name, down):
    n = len(down)
    tot, P = L.profile(down, n)
    fair, boundary, interior, tight = L.classify(tot, P)
    print(f"\n{name}: down={down} e={tot} width={L.width_of(down, n)} tight={tight}")
    print("   interior:", [(p, str(q)) for p, q in interior])
    print("   all p:", {p: str(q) for p, q in P.items()})


# 0=x 1=y 2=z ; 3<1 (w1<y), 4<2 (w2<z), 5<0 (w3<x)
show("cyclic6 (w1<y,w2<z,w3<x)", (32, 8, 16, 0, 0, 0))
show("B3 (the tight seed)", L.B3)
