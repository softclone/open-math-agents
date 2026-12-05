"""c_interop.py — ctypes upgrade path for the census canonical hot core.

Loads canon.dll (built from canon.c with MSVC BuildTools cl.exe /O2 /LD).
Exposes:
  canonical_c(down, n)        -> tuple   (single poset)
  canonical_batch(downs, n)   -> [tuple] (whole chunk; amortizes ctypes overhead)

numpy 2.4.5 is present on the rig interpreter (C:/Python313) and is used to pack
the uint16 down-mask matrix contiguously for the batch call.  This is the
deployable C floor: identical min-code to opt_core.canonical_opt, ~C speed.
"""
import ctypes, os
import numpy as np

_dir = os.path.dirname(os.path.abspath(__file__))
_dll = os.path.join(_dir, "canon.dll")
_lib = ctypes.CDLL(_dll)
_U16P = ctypes.POINTER(ctypes.c_uint16)
_lib.canon_c.argtypes = [_U16P, ctypes.c_int, _U16P]
_lib.canon_c.restype = None
_lib.canon_batch.argtypes = [_U16P, ctypes.c_int, ctypes.c_int, _U16P]
_lib.canon_batch.restype = None


def canonical_c(down, n):
    a = (ctypes.c_uint16 * n)(*down)
    out = (ctypes.c_uint16 * n)()
    _lib.canon_c(a, n, out)
    return tuple(out)


def canonical_batch(downs, n):
    arr = np.ascontiguousarray(downs, dtype=np.uint16)
    if arr.size == 0:
        return []
    if arr.ndim == 1:
        arr = arr.reshape(1, n)
    count = arr.shape[0]
    out = np.empty((count, n), dtype=np.uint16)
    _lib.canon_batch(arr.ctypes.data_as(_U16P), n, count,
                     out.ctypes.data_as(_U16P))
    return [tuple(int(x) for x in row) for row in out]
