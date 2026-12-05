/* desk3_core.c -- ORBIT-DEDUP-AT-SOURCE census core (desk3, 2026-12-04)
 *
 * One pass over a level-k parent file: enumerate extension data (D,U),
 * Aut(P)-orbit-dedup it, build each orbit representative's child Q, test the
 * marked construction key KEY(Q,z) = (h1, h2, exact) for minimality over
 * z in Q, and count / emit / tight-test the accepted children (= unlabeled
 * posets of size k+1, each EXACTLY ONCE: no merge, no per-child relabeling).
 *
 * build (zig cc, no MSVC / no gcc needed):
 *     python -m ziglang cc -O2 -o desk3_core.exe desk3_core.c
 * run:
 *     desk3_core.exe <levelfile> <k> <start> <count> <mode> [outfile]
 *     mode = count | emit | tight
 *
 * GP841: every number printed here is measured in this process.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#define MAXN 14
#define MAXSUP 8192            /* 1<<13 */
#ifndef HSEED
#define HSEED 0x5EA7D3C0FFEEULL
#endif
#ifndef MAXAUT
#define MAXAUT 4096
#endif
#define MAXEXT 60000

static uint64_t MIX[20][20];

static inline int pc(unsigned x) { return __builtin_popcount(x); }

/* ------------------------------------------------------------------ poset */
static uint16_t Qd[MAXN], Qu[MAXN];
static int QN;
static int Dsz[MAXN], Usz[MAXN];
static uint64_t Htot;

static void set_poset(const uint16_t *q, int m) {
    QN = m;
    for (int i = 0; i < m; i++) Qd[i] = q[i];
    for (int i = 0; i < m; i++) Qu[i] = 0;
    for (int i = 0; i < m; i++)
        for (unsigned d = q[i]; d; d &= d - 1) {
            int j = __builtin_ctz(d);
            Qu[j] = (uint16_t)(Qu[j] | (1u << i));
        }
    Htot = 0;
    for (int i = 0; i < m; i++) {
        Dsz[i] = pc(Qd[i]);
        Usz[i] = pc(Qu[i]);
        Htot += MIX[Dsz[i]][Usz[i]];
    }
}

/* hash of the (down,up)-profile of Q - z   (order-independent multiset hash) */
static inline uint64_t h1z(int z) {
    uint64_t h = Htot - MIX[Dsz[z]][Usz[z]];
    for (unsigned d = Qd[z]; d; d &= d - 1) {
        int i = __builtin_ctz(d);
        h -= MIX[Dsz[i]][Usz[i]] - MIX[Dsz[i]][Usz[i] - 1];
    }
    for (unsigned d = Qu[z]; d; d &= d - 1) {
        int i = __builtin_ctz(d);
        h -= MIX[Dsz[i]][Usz[i]] - MIX[Dsz[i] - 1][Usz[i]];
    }
    return h;
}

/* hash of the profile of subdiv(Q,z): z -> w1<w2, down(w1)=down(z), up(w2)=up(z) */
static inline uint64_t h2z(int z) {
    uint64_t h = h1z(z);
    int dz = Dsz[z], uz = Usz[z];
    h += MIX[dz][1] + MIX[dz + 1][uz] - MIX[dz][uz];
    for (unsigned d = Qd[z]; d; d &= d - 1) {
        int j = __builtin_ctz(d);
        h += MIX[Dsz[j]][Usz[j] + 1] - MIX[Dsz[j]][Usz[j]];
    }
    return h;
}

/* ------------------------------------------------ canonical form (fallback) */
static const uint16_t *CD;
static uint16_t CDU[MAXN];
static int CM;
static int CBLK[MAXN];
static int CBEL[MAXN];
static int CBSTART[MAXN], CBLEN[MAXN], CBN;
static int CPERM[MAXN], CINV[MAXN];
static unsigned char CUSED[MAXN];
static uint16_t CBEST[MAXN], CCUR[MAXN];
static int CINIT;
static long CLEAVES;

static int CPIN;

static void canon_setup(const uint16_t *d, int m, int pin) {
    CD = d;
    CM = m;
    CPIN = pin;
    for (int i = 0; i < m; i++) CDU[i] = 0;
    for (int i = 0; i < m; i++)
        for (unsigned x = d[i]; x; x &= x - 1) {
            int j = __builtin_ctz(x);
            CDU[j] = (uint16_t)(CDU[j] | (1u << i));
        }
    int order[MAXN], nord = 0;
    for (int i = 0; i < m; i++) if (i != pin) order[nord++] = i;
    for (int a = 0; a < nord; a++)
        for (int b = a + 1; b < nord; b++) {
            int ia = order[a], ib = order[b];
            int ka = pc(d[ia]) * 32 + pc(CDU[ia]);
            int kb = pc(d[ib]) * 32 + pc(CDU[ib]);
            if (kb < ka || (kb == ka && ib < ia)) { int t = order[a]; order[a] = order[b]; order[b] = t; }
        }
    CBN = 0;
    for (int a = 0; a < nord; a++) {
        int i = order[a];
        int key = pc(d[i]) * 32 + pc(CDU[i]);
        int prevkey = (a > 0) ? pc(d[order[a - 1]]) * 32 + pc(CDU[order[a - 1]]) : -1;
        if (a == 0 || key != prevkey) {
            CBSTART[CBN] = a;
            CBLEN[CBN] = 1;
            CBN++;
        } else {
            CBLEN[CBN - 1]++;
        }
        CBEL[a] = i;
    }
    for (int a = 0; a < m; a++) CBLK[a] = 0;
    for (int c = 0; c < CBN; c++)
        for (int t = 0; t < CBLEN[c]; t++) CBLK[CBSTART[c] + t] = c;
    if (pin >= 0) CBLK[m - 1] = -1;
}

static void canon_leaf(void) {
    CLEAVES++;
    for (int ni = 0; ni < CM; ni++) {
        int oi = CPERM[ni];
        unsigned d = CD[oi];
        uint16_t r = 0;
        while (d) {
            int b = __builtin_ctz(d);
            d &= d - 1;
            r = (uint16_t)(r | (1u << CINV[b]));
        }
        CCUR[ni] = r;
    }
    if (!CINIT) {
        memcpy(CBEST, CCUR, sizeof(uint16_t) * CM);
        CINIT = 1;
        return;
    }
    for (int i = 0; i < CM; i++) {
        if (CCUR[i] < CBEST[i]) { memcpy(CBEST, CCUR, sizeof(uint16_t) * CM); return; }
        if (CCUR[i] > CBEST[i]) return;
    }
}

static void canon_rec(int pos) {
    if (CPIN >= 0 && pos == CM - 1) {
        CPERM[pos] = CPIN;
        CINV[CPIN] = pos;
        CUSED[CPIN] = 1;
        canon_rec(pos + 1);
        CUSED[CPIN] = 0;
        return;
    }
    if (pos == CM) { canon_leaf(); return; }
    int b = CBLK[pos];
    int tried[MAXN], ntried = 0;
    for (int k = 0; k < CBLEN[b]; k++) {
        int j = CBEL[CBSTART[b] + k];
        if (CUSED[j]) continue;
        int twin = 0;
        for (int t = 0; t < ntried; t++) {
            int j2 = tried[t];
            if (CD[j] == CD[j2] && CDU[j] == CDU[j2]) { twin = 1; break; }
        }
        if (twin) continue;
        tried[ntried++] = j;
        CPERM[pos] = j;
        CINV[j] = pos;
        CUSED[j] = 1;
        canon_rec(pos + 1);
        CUSED[j] = 0;
    }
}

/* canonical form of an m-element poset with down masks d; result in CBEST */
static void canon(const uint16_t *d, int m) {
    canon_setup(d, m, -1);
    CINIT = 0;
    memset(CUSED, 0, sizeof(CUSED));
    canon_rec(0);
}

/* COMPLETE canonical form of the marked poset (Q,z): z pinned at label m-1,
   the other m-1 labels block-sorted by (down,up) degree.  Two marked posets
   are isomorphic iff these forms are equal. */
static void canon_pin(const uint16_t *d, int m, int z) {
    canon_setup(d, m, z);
    CINIT = 0;
    memset(CUSED, 0, sizeof(CUSED));
    canon_rec(0);
}

static void build_subdiv(const uint16_t *q, int m, int z, uint16_t *out) {
    int nw1 = m - 1, nw2 = m;
    for (int i = 0; i < m; i++) {
        if (i == z) continue;
        int ni = (i < z) ? i : i - 1;
        unsigned d = q[i];
        uint16_t r = 0;
        while (d) {
            int b = __builtin_ctz(d);
            d &= d - 1;
            if (b == z) continue;
            int nb = (b < z) ? b : b - 1;
            r = (uint16_t)(r | (1u << nb));
        }
        out[ni] = r;
    }
    uint16_t d1 = 0;
    for (unsigned d = q[z]; d; d &= d - 1) {
        int b = __builtin_ctz(d);
        int nb = (b < z) ? b : b - 1;
        d1 = (uint16_t)(d1 | (1u << nb));
    }
    out[nw1] = d1;
    out[nw2] = (uint16_t)(d1 | (1u << nw1));
    for (int i = 0; i < m; i++) {
        if (i == z) continue;
        if ((q[i] >> z) & 1) {
            int ni = (i < z) ? i : i - 1;
            out[ni] = (uint16_t)(out[ni] | (1u << nw2));
        }
    }
}

/* compare the marked posets (Q,z1) and (Q,z2):  -1 / 0 / +1.
   Complete: equal forms <=> z1,z2 are in the same Aut(Q) orbit. */
static int subdiv_cmp(const uint16_t *q, int m, int z1, int z2) {
    static uint16_t ca[MAXN], cb[MAXN];
    canon_pin(q, m, z1);
    memcpy(ca, CBEST, sizeof(uint16_t) * m);
    canon_pin(q, m, z2);
    memcpy(cb, CBEST, sizeof(uint16_t) * m);
    for (int i = 0; i < m; i++) {
        if (ca[i] < cb[i]) return -1;
        if (ca[i] > cb[i]) return 1;
    }
    return 0;
}

/* ------------------------------------------------------------------ counters */
static struct {
    long long raw, orbits, accepted, h1cmp, h2cmp, isocalls, leaves;
    long long aut_calls, aut_nontriv, aut_capped;
    double aut_s, iso_s;
} C;

/* ------------------------------------------------------------------ aut group */
static int AUT_ORDER[MAXN];
static int AUT_PERM[MAXN];
static unsigned char AUT_USED[MAXN];
static int AUT_OUT[MAXAUT][MAXN];

static int aut_rec(int k, int n, const uint16_t *d, int np) {
    if (k == n) {
        memcpy(AUT_OUT[np], AUT_PERM, sizeof(int) * n);
        return np + 1;
    }
    int i = AUT_ORDER[k];
    int di = Dsz[i], ui = Usz[i];
    for (int j = 0; j < n; j++) {
        if (AUT_USED[j] || Dsz[j] != di || Usz[j] != ui) continue;
        int ok = 1;
        for (int kk = 0; kk < k; kk++) {
            int ii = AUT_ORDER[kk], jj = AUT_PERM[ii];
            if (((d[i] >> ii) & 1) != ((d[j] >> jj) & 1)) { ok = 0; break; }
            if (((d[ii] >> i) & 1) != ((d[jj] >> j) & 1)) { ok = 0; break; }
        }
        if (!ok) continue;
        AUT_PERM[i] = j;
        AUT_USED[j] = 1;
        np = aut_rec(k + 1, n, d, np);
        AUT_USED[j] = 0;
        if (np >= MAXAUT) return np;
    }
    return np;
}

static int aut_group(const uint16_t *d, int n) {
    set_poset(d, n);
    int freq[MAXN][2], nf = 0;
    int cls[MAXN];
    for (int i = 0; i < n; i++) {
        int f = -1;
        for (int c = 0; c < nf; c++)
            if (freq[c][0] == Dsz[i] && freq[c][1] == Usz[i]) { f = c; break; }
        if (f < 0) { freq[nf][0] = Dsz[i]; freq[nf][1] = Usz[i]; f = nf++; }
        cls[i] = f;
    }
    int cf[64];
    for (int c = 0; c < nf; c++) cf[c] = 0;
    for (int i = 0; i < n; i++) cf[cls[i]]++;
    for (int i = 0; i < n; i++) AUT_ORDER[i] = i;
    for (int a = 0; a < n; a++)
        for (int b = a + 1; b < n; b++) {
            int ia = AUT_ORDER[a], ib = AUT_ORDER[b];
            int ka = cf[cls[ia]], kb = cf[cls[ib]];
            if (kb < ka || (kb == ka && cls[ib] < cls[ia])) { int t = AUT_ORDER[a]; AUT_ORDER[a] = AUT_ORDER[b]; AUT_ORDER[b] = t; }
        }
    memset(AUT_USED, 0, sizeof(AUT_USED));
    return aut_rec(0, n, d, 0);
}

/* ------------------------------------------------------------------ extensions */
static uint16_t ORD_D[MAXSUP], ORD_U[MAXSUP], INTER[MAXSUP];
static int IDEALS[MAXSUP];
static int UPM[MAXSUP], UPI[MAXSUP];
static int EXT_D[MAXEXT], EXT_U[MAXEXT];
#define MAXCH 8192
static uint16_t CHILD[MAXCH][MAXN];
static int NCH;

static int enum_ext(int n, const uint16_t *d) {
    int size = 1 << n, full = size - 1;
    uint16_t up[MAXN];
    for (int i = 0; i < n; i++) up[i] = 0;
    for (int i = 0; i < n; i++)
        for (unsigned x = d[i]; x; x &= x - 1) {
            int j = __builtin_ctz(x);
            up[j] = (uint16_t)(up[j] | (1u << i));
        }
    int nid = 0, nup = 0;
    ORD_D[0] = 0; IDEALS[nid++] = 0;
    ORD_U[0] = 0; INTER[0] = (uint16_t)full;
    UPM[nup] = 0; UPI[nup] = full; nup++;
    for (int S = 1; S < size; S++) {
        int b = S & -S, i = __builtin_ctz((unsigned)S), prev = S ^ b;
        uint16_t od = (uint16_t)(ORD_D[prev] | d[i]);
        ORD_D[S] = od;
        if ((od & (full ^ S)) == 0) IDEALS[nid++] = S;
        uint16_t ou = (uint16_t)(ORD_U[prev] | up[i]);
        ORD_U[S] = ou;
        uint16_t iv = (uint16_t)(INTER[prev] & d[i]);
        INTER[S] = iv;
        if ((ou & (full ^ S)) == 0) { UPM[nup] = S; UPI[nup] = iv; nup++; }
    }
    int ne = 0;
    for (int a = 0; a < nid; a++) {
        int Dm = IDEALS[a];
        for (int b = 0; b < nup; b++)
            if ((Dm & ~UPI[b]) == 0) {
                if (ne < MAXEXT) { EXT_D[ne] = Dm; EXT_U[ne] = UPM[b]; ne++; }
            }
    }
    return ne;
}

/* ------------------------------------------------------------------ key test */
static int accept_child(const uint16_t *q, int m, int x) {
    set_poset(q, m);
    uint64_t a1 = h1z(x), a2 = 0;
    int have2 = 0;
    for (int z = 0; z < m; z++) {
        if (z == x) continue;
        C.h1cmp++;
        uint64_t b1 = h1z(z);
        if (b1 < a1) return 0;
        if (b1 > a1) continue;
        C.h2cmp++;
        if (!have2) { a2 = h2z(x); have2 = 1; }
        uint64_t b2 = h2z(z);
        if (b2 < a2) return 0;
        if (b2 > a2) continue;
        C.isocalls++;
        clock_t tt = clock();
        int cmp = subdiv_cmp(q, m, x, z);
        C.iso_s += (double)(clock() - tt) / CLOCKS_PER_SEC;
        if (cmp < 0) return 0;
    }
    return 1;
}


/* ---------------------------------------------------------------- tight dump */
static void dump_tight_rec(FILE *out, long long idx, const uint16_t *P, int k,
                           const uint16_t *Q, int m) {
    fwrite(&idx, sizeof(long long), 1, out);
    fwrite(P, 2, (size_t)k, out);
    fwrite(Q, 2, (size_t)m, out);
}
/* ------------------------------------------------------------------ tight test */
static uint32_t LEXT_P[MAXSUP], LEXT_Q[MAXSUP];
static int IDP[MAXSUP], IDQ[MAXSUP];
static long long CNT[MAXN * MAXN];
static unsigned char INQ[MAXSUP];

static int tight_test(const uint16_t *q, int n, uint32_t *total_out) {
    int size = 1 << n, full = size - 1;
    uint16_t up[MAXN];
    for (int i = 0; i < n; i++) up[i] = 0;
    for (int i = 0; i < n; i++)
        for (unsigned x = q[i]; x; x &= x - 1) {
            int j = __builtin_ctz(x);
            up[j] = (uint16_t)(up[j] | (1u << i));
        }
    int nid = 0, nup = 0;
    ORD_D[0] = 0; IDP[nid++] = 0;
    ORD_U[0] = 0; IDQ[nup++] = 0;
    for (int S = 1; S < size; S++) {
        int b = S & -S, i = __builtin_ctz((unsigned)S), prev = S ^ b;
        uint16_t od = (uint16_t)(ORD_D[prev] | q[i]);
        ORD_D[S] = od;
        if ((od & (full ^ S)) == 0) IDP[nid++] = S;
        uint16_t ou = (uint16_t)(ORD_U[prev] | up[i]);
        ORD_U[S] = ou;
        if ((ou & (full ^ S)) == 0) IDQ[nup++] = S;
    }
    memset(LEXT_P, 0, sizeof(uint32_t) * (size_t)size);
    memset(LEXT_Q, 0, sizeof(uint32_t) * (size_t)size);
    LEXT_P[0] = 1;
    for (int a = 1; a < nid; a++) {
        int I = IDP[a];
        uint32_t t = 0;
        for (unsigned s = (unsigned)I; s; s &= s - 1) {
            int i = __builtin_ctz(s);
            if ((up[i] & I) == 0) t += LEXT_P[I ^ (1 << i)];
        }
        LEXT_P[I] = t;
    }
    LEXT_Q[0] = 1;
    for (int a = 1; a < nup; a++) {
        int U = IDQ[a];
        uint32_t t = 0;
        for (unsigned s = (unsigned)U; s; s &= s - 1) {
            int i = __builtin_ctz(s);
            if ((q[i] & U) == 0) t += LEXT_Q[U ^ (1 << i)];
        }
        LEXT_Q[U] = t;
    }
    uint32_t total = LEXT_P[full];
    *total_out = total;
    if (!total) return 0;
    memset(CNT, 0, sizeof(CNT));
    memset(INQ, 0, (size_t)size);
    for (int a = 0; a < nup; a++) INQ[IDQ[a]] = 1;
    for (int a = 0; a < nid; a++) {
        int Dm = IDP[a];
        int Cc = full ^ Dm;
        if (!INQ[Cc]) continue;
        uint32_t v = LEXT_P[Dm];
        if (!v) continue;
        for (unsigned s = (unsigned)Cc; s; s &= s - 1) {
            int i = __builtin_ctz(s);
            if ((q[i] & Cc) == 0) {
                long long w = (long long)v * LEXT_Q[Cc ^ (1 << i)];
                if (w) {
                    for (unsigned xx = (unsigned)Dm; xx; xx &= xx - 1)
                        CNT[__builtin_ctz(xx) * n + i] += w;
                }
            }
        }
    }
    int nfair = 0;
    for (int x = 0; x < n; x++)
        for (int y = x + 1; y < n; y++) {
            long long c3 = 3 * CNT[x * n + y];
            if (c3 >= (long long)total && c3 <= 2LL * total) {
                if (c3 != (long long)total && c3 != 2LL * total) return 0;
                nfair++;
            }
        }
    return nfair > 0;
}

/* ------------------------------------------------------------------ main loop */
static void splitmix_init(uint64_t seed) {
    uint64_t s = seed;
    for (int i = 0; i < 20; i++)
        for (int j = 0; j < 20; j++) {
            uint64_t z = (s += 0x9E3779B97F4A7C15ULL);
            z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
            z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
            MIX[i][j] = z ^ (z >> 31);
        }
}

int main(int argc, char **argv) {
    if (argc < 6) {
        fprintf(stderr, "usage: %s levelfile k start count mode [outfile]\n", argv[0]);
        return 2;
    }
    const char *path = argv[1];
    int k = atoi(argv[2]);
    long long start = atoll(argv[3]);
    long long count = atoll(argv[4]);
    const char *mode = argv[5];

    splitmix_init(HSEED);

    FILE *f = fopen(path, "rb");
    if (!f) { fprintf(stderr, "cannot open %s\n", path); return 1; }
    if (fseek(f, (long)(start * k * 2), SEEK_SET) != 0) return 1;
    uint16_t *buf = malloc((size_t)count * k * 2 + 8);
    if (!buf) return 1;
    size_t got = fread(buf, 2, (size_t)count * k, f);
    fclose(f);
    long long npar = (long long)(got / (size_t)k);

    FILE *out = NULL;
    if (argc > 6 && mode[0] != 'c') {
        out = fopen(argv[6], "wb");
        if (!out) { fprintf(stderr, "cannot write %s\n", argv[6]); return 1; }
    }

    clock_t t0 = clock();
    long long tight_found = 0, emitted = 0;
    int m = k + 1;
    if (mode[0] == 'T') {              /* debug: tight test only (no generation) */
        long long nt = 0, tt = 0;
        for (long long p = 0; p < npar; p++) {
            uint32_t total;
            if (tight_test(buf + p * k, k, &total)) nt++;
            tt++;
        }
        double s2 = (double)(clock() - t0) / CLOCKS_PER_SEC;
        printf("posets=%lld tight=%lld sec=%.3f us/poset=%.2f\n", tt, nt, s2,
               tt ? s2 * 1e6 / tt : 0.0);
        free(buf);
        return 0;
    }
    if (mode[0] == 'C') {              /* debug: print canonical forms */
        for (long long p = 0; p < npar; p++) {
            canon(buf + p * k, k);
            for (int i = 0; i < k; i++) printf("%u%c", CBEST[i], i + 1 == k ? '\n' : ' ');
        }
        free(buf);
        return 0;
    }
    for (long long p = 0; p < npar; p++) {
        const uint16_t *P = buf + p * k;
        int np;
        if (k >= 1) { np = aut_group(P, k); C.aut_calls++; if (np > 1) C.aut_nontriv++; }
        else np = 1;
        int ne;
        if (k >= 1) ne = enum_ext(k, P);
        else { EXT_D[0] = 0; EXT_U[0] = 0; ne = 1; }
        C.raw += ne;
        NCH = 0;
        if (np >= MAXAUT) {
            C.aut_capped++;
            /* high symmetry: no group available.  Accept-test EVERY extension
               (each is a distinct construction), then dedup the ACCEPTED
               children by class.  Exact: within-parent orbit duplicates are
               the only duplicates the rule can produce. */
            static uint16_t acc_can[MAXCH][MAXN];
            for (int e = 0; e < ne; e++) {
                uint16_t Qc[MAXN];
                for (int i = 0; i < k; i++) Qc[i] = P[i];
                Qc[k] = (uint16_t)EXT_D[e];
                for (unsigned s = (unsigned)EXT_U[e]; s; s &= s - 1)
                    Qc[__builtin_ctz(s)] |= (uint16_t)(1u << k);
                if (!accept_child(Qc, m, k)) continue;
                canon(Qc, m);
                int dup = 0;
                for (int a = 0; a < NCH; a++)
                    if (memcmp(acc_can[a], CBEST, sizeof(uint16_t) * m) == 0) { dup = 1; break; }
                if (!dup && NCH < MAXCH) {
                    memcpy(acc_can[NCH], CBEST, sizeof(uint16_t) * m);
                    memcpy(CHILD[NCH], Qc, sizeof(uint16_t) * m);
                    NCH++;
                }
            }
            C.orbits += ne;
            C.accepted += NCH;
            if (mode[0] == 'e') {
                for (int e = 0; e < NCH; e++) { fwrite(CHILD[e], 2, (size_t)m, out); emitted++; }
            } else if (mode[0] == 't') {
                for (int e = 0; e < NCH; e++) {
                    uint32_t total;
                    if (tight_test(CHILD[e], m, &total)) {
                        tight_found++;
                        if (out) dump_tight_rec(out, start + p, P, k, CHILD[e], m);
                    }
                }
            }
            continue;
        } else {
            for (int e = 0; e < ne; e++) {
                int Dm = EXT_D[e], U = EXT_U[e];
                int bD = Dm, bU = U;
                if (np > 1) {
                    for (int a = 0; a < np; a++) {
                        int rD = 0, rU = 0;
                        for (unsigned s = (unsigned)Dm; s; s &= s - 1) rD |= 1 << AUT_OUT[a][__builtin_ctz(s)];
                        for (unsigned s = (unsigned)U; s; s &= s - 1) rU |= 1 << AUT_OUT[a][__builtin_ctz(s)];
                        if (rD < bD || (rD == bD && rU < bU)) { bD = rD; bU = rU; }
                    }
                }
                EXT_D[e] = bD;
                EXT_U[e] = bU;
            }
            for (int e = 0; e < ne; e++) {
                int dup = 0;
                for (int a = 0; a < NCH; a++) {
                    if (EXT_D[a] == EXT_D[e] && EXT_U[a] == EXT_U[e]) { dup = 1; break; }
                }
                if (!dup) {
                    if (NCH < MAXCH) {
                        EXT_D[NCH] = EXT_D[e]; EXT_U[NCH] = EXT_U[e];
                        for (int i = 0; i < k; i++) CHILD[NCH][i] = P[i];
                        CHILD[NCH][k] = (uint16_t)EXT_D[e];
                        for (unsigned s = (unsigned)EXT_U[e]; s; s &= s - 1)
                            CHILD[NCH][__builtin_ctz(s)] |= (uint16_t)(1u << k);
                        NCH++;
                    }
                }
            }
        }
        C.orbits += NCH;
        for (int e = 0; e < NCH; e++) {
            const uint16_t *Qc = CHILD[e];
            if (!accept_child(Qc, m, k)) continue;
            C.accepted++;
            if (mode[0] == 'e') {
                fwrite(Qc, 2, (size_t)m, out);
                emitted++;
            } else if (mode[0] == 't') {
                uint32_t total;
                if (tight_test(Qc, m, &total)) {
                    tight_found++;
                    if (out) dump_tight_rec(out, start + p, P, k, Qc, m);
                }
            }
        }
    }
    double sec = (double)(clock() - t0) / CLOCKS_PER_SEC;
    printf("parents=%lld k=%d raw=%lld orbits=%lld accepted=%lld "
           "raw/acc=%.3f orb/acc=%.3f h1cmp=%lld h2cmp=%lld iso=%lld "
           "aut_nontriv=%lld aut_capped=%lld iso_s=%.2f "
           "tight=%lld emitted=%lld sec=%.3f par/s=%.0f us/orbit=%.2f\n",
           npar, k, C.raw, C.orbits, C.accepted,
           C.accepted ? (double)C.raw / C.accepted : 0.0,
           C.accepted ? (double)C.orbits / C.accepted : 0.0,
           C.h1cmp, C.h2cmp, C.isocalls, C.aut_nontriv, C.aut_capped, C.iso_s,
           tight_found, emitted, sec,
           sec > 0 ? npar / sec : 0.0,
           C.orbits ? sec * 1e6 / C.orbits : 0.0);
    if (out) fclose(out);
    free(buf);
    return 0;
}
