/* canon.c — C99 port of the census canonical hot core (twin-pruning + incremental
 * branch-and-bound).  n <= 12, masks fit uint16_t.  Same min-code as
 * peel_memo.canonical / opt_core.canonical_opt (ordered relabeled down-mask tuple,
 * new labels laid out block-by-block in sorted (|down|,|up|) order).
 *
 * Build (MSVC BuildTools, found on this host):
 *   call vcvars64.bat
 *   cl /O2 /LD /Fe:canon.dll canon.c
 * Export: canon_c(const uint16_t* down, int n, uint16_t* out)  -> out[0..n-1].
 */
#include <stdint.h>
#include <string.h>

#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT
#endif

typedef struct {
    int n;
    const uint16_t *down;
    uint16_t up[12];
    int dd[12], uu[12];          /* popcount(down[i]), popcount(up[i]) */
    int slot_block[12];          /* block id of new label pos */
    int blk_start[13], blk_len[13];
    int blk_idx[12];             /* old indices grouped by block, in block order */
    int prev_twin[12];
    int perm[12], inv[12];
    uint16_t nd[12];
    uint16_t best[12];
    int have_best;
    unsigned char used[12];
} Ctx;

static int popc(uint16_t m){ int c=0; while(m){ m&=m-1; c++; } return c; }
/* portable count-trailing-zeros for nonzero 16-bit mask (MSVC has no __builtin_ctz) */
static int ctz16(uint16_t m){ int j=0; while(!(m&1)){ m>>=1; j++; } return j; }
/* numeric lexicographic compare of uint16 rows (NOT memcmp: little-endian byte
 * order would mis-rank masks >= 256).  returns 1 iff a < b. */
static int less16(const uint16_t *a, const uint16_t *b, int n){
    for(int i=0;i<n;i++){ if(a[i]<b[i]) return 1; if(a[i]>b[i]) return 0; }
    return 0;
}

static void rec(Ctx *c, int pos){
    int n=c->n;
    if(pos==n){
        if(!c->have_best || less16(c->nd,c->best,n)){
            memcpy(c->best,c->nd,n*sizeof(uint16_t));
            c->have_best=1;
        }
        return;
    }
    int bi=c->slot_block[pos];
    int start=c->blk_start[bi], len=c->blk_len[bi];
    for(int t=0;t<len;t++){
        int oi=c->blk_idx[start+t];
        if(c->used[oi]) continue;
        int pt=c->prev_twin[oi];
        if(pt!=-1 && !c->used[pt]) continue;   /* twin: smaller twin first */
        c->perm[pos]=oi; c->inv[oi]=pos; c->used[oi]=1;
        /* incremental row for new label pos: predecessors already placed */
        uint16_t m=0, dm=c->down[oi];
        while(dm){ int j=ctz16(dm); dm&=dm-1;
                   int ij=c->inv[j]; if(ij!=-1) m|=(uint16_t)(1u<<ij); }
        c->nd[pos]=m;
        /* earlier rows gain bit `pos` where they precede oi */
        uint16_t uoi=c->up[oi];
        int changed[12], nc=0;
        for(int ni=0;ni<pos;ni++){
            if((uoi>>c->perm[ni])&1){ c->nd[ni]|=(uint16_t)(1u<<pos); changed[nc++]=ni; }
        }
        /* branch & bound: prefix is a lex lower bound on any completion */
        int prune=0;
        if(c->have_best){
            for(int ni=0;ni<=pos;ni++){
                if(c->nd[ni]<c->best[ni]) break;
                if(c->nd[ni]>c->best[ni]){ prune=1; break; }
            }
        }
        if(!prune) rec(c,pos+1);
        for(int k=0;k<nc;k++) c->nd[changed[k]]&=(uint16_t)~(1u<<pos);
        c->nd[pos]=0;
        c->used[oi]=0; c->inv[oi]=-1; c->perm[pos]=-1;
    }
}

EXPORT void canon_c(const uint16_t *down, int n, uint16_t *out){
    if(n<=0){ return; }
    Ctx c; memset(&c,0,sizeof(c));
    c.n=n; c.down=down; c.have_best=0;
    for(int i=0;i<n;i++){ c.up[i]=0; c.inv[i]=-1; c.perm[i]=-1; c.prev_twin[i]=-1; }
    for(int i=0;i<n;i++){ uint16_t dm=down[i];
        while(dm){ int j=ctz16(dm); dm&=dm-1; c.up[j]|=(uint16_t)(1u<<i); } }
    for(int i=0;i<n;i++){ c.dd[i]=popc(down[i]); c.uu[i]=popc(c.up[i]); }
    /* sort old indices by (dd,uu) ascending -> block order */
    int order[12]; for(int i=0;i<n;i++) order[i]=i;
    for(int a=1;a<n;a++){ int key=order[a],kd=c.dd[key],ku=c.uu[key],b=a-1;
        while(b>=0 && (c.dd[order[b]]>kd || (c.dd[order[b]]==kd && c.uu[order[b]]>ku))){
            order[b+1]=order[b]; b--; }
        order[b+1]=key; }
    /* group into blocks of equal (dd,uu); build slot_block + blk_idx */
    int nb=0, pos=0;
    for(int a=0;a<n;){
        int b=a; while(b<n && c.dd[order[b]]==c.dd[order[a]] && c.uu[order[b]]==c.uu[order[a]]) b++;
        c.blk_start[nb]=pos; c.blk_len[nb]=b-a;
        for(int t=a;t<b;t++){ c.blk_idx[pos++]=order[t]; }
        for(int p=c.blk_start[nb];p<pos;p++) c.slot_block[p]=nb;
        nb++; a=b;
    }
    /* prev_twin: within each block, immediate smaller old-index with same down&up */
    for(int bi=0;bi<nb;bi++){
        int s=c.blk_start[bi], len=c.blk_len[bi];
        for(int t=0;t<len;t++){ int oi=c.blk_idx[s+t];
            for(int u=t-1;u>=0;u--){ int oj=c.blk_idx[s+u];
                if(c.down[oi]==c.down[oj] && c.up[oi]==c.up[oj]){ c.prev_twin[oi]=oj; break; } }
        }
    }
    rec(&c,0);
    if(c.have_best) memcpy(out,c.best,n*sizeof(uint16_t));
    else memset(out,0,n*sizeof(uint16_t));
}

/* Batch: canonicalize `count` posets of size n laid out row-major in `downs`
 * (count*n uint16).  Results written row-major to `outs`.  Amortizes the ctypes
 * call overhead across a whole chunk of children. */
EXPORT void canon_batch(const uint16_t *downs, int n, int count, uint16_t *outs){
    for(int r=0;r<count;r++)
        canon_c(downs + (size_t)r*n, n, outs + (size_t)r*n);
}
