/*
 * Standalone Canonical C Linpack Benchmark (Rolled / Unrolled)
 * Compatible with LLVM / Clang vectorizer passes and Laya Director
 *
 * Computes LU factorization (dgefa) and triangular solve (dgesl).
 * Standard operation count: (2/3)*N^3 + 2*N^2 FLOPs.
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
#include <string.h>

#ifndef PREC
#define PREC double
#endif

typedef PREC REAL;

#define ZERO ((REAL)0.0)
#define ONE  ((REAL)1.0)

/* High-resolution timer */
static inline double get_time_sec(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
}

/* BLAS Prototypes */
void matgen(REAL a[], int lda, int n, REAL b[], REAL *norma);
void dgefa(REAL a[], int lda, int n, int ipvt[], int *info);
void dgesl(REAL a[], int lda, int n, int ipvt[], REAL b[], int job);
void daxpy(int n, REAL da, REAL dx[], int incx, REAL dy[], int incy);
REAL ddot(int n, REAL dx[], int incx, REAL dy[], int incy);
void dscal(int n, REAL da, REAL dx[], int incx);
int  idamax(int n, REAL dx[], int incx);

/* Pseudo-random matrix generator */
void matgen(REAL a[], int lda, int n, REAL b[], REAL *norma) {
    int init = 1325;
    *norma = ZERO;
    for (int j = 0; j < n; j++) {
        for (int i = 0; i < n; i++) {
            init = (int)(((long)3125 * (long)init) % 65536L);
            a[lda * j + i] = (REAL)((init - 32768.0) / 16384.0);
            if (a[lda * j + i] > *norma) {
                *norma = a[lda * j + i];
            }
        }
    }
    for (int i = 0; i < n; i++) {
        b[i] = ZERO;
    }
    for (int j = 0; j < n; j++) {
        for (int i = 0; i < n; i++) {
            b[i] += a[lda * j + i];
        }
    }
}

/* LU Factorization (Gaussian elimination with partial pivoting) */
void dgefa(REAL a[], int lda, int n, int ipvt[], int *info) {
    *info = 0;
    int nm1 = n - 1;
    if (nm1 >= 0) {
        for (int k = 0; k < nm1; k++) {
            int kp1 = k + 1;
            /* Pivot search */
            int l = idamax(n - k, &a[lda * k + k], 1) + k;
            ipvt[k] = l;

            if (a[lda * k + l] != ZERO) {
                if (l != k) {
                    REAL t = a[lda * k + l];
                    a[lda * k + l] = a[lda * k + k];
                    a[lda * k + k] = t;
                }
                /* Multipliers */
                REAL t = -ONE / a[lda * k + k];
                dscal(n - kp1, t, &a[lda * k + kp1], 1);

                /* Row elimination with column indexing */
                for (int j = kp1; j < n; j++) {
                    t = a[lda * j + l];
                    if (l != k) {
                        a[lda * j + l] = a[lda * j + k];
                        a[lda * j + k] = t;
                    }
                    daxpy(n - kp1, t, &a[lda * k + kp1], 1, &a[lda * j + kp1], 1);
                }
            } else {
                *info = k;
            }
        }
    }
    ipvt[n - 1] = n - 1;
    if (a[lda * (n - 1) + (n - 1)] == ZERO) {
        *info = n - 1;
    }
}

/* Triangular solve */
void dgesl(REAL a[], int lda, int n, int ipvt[], REAL b[], int job) {
    int nm1 = n - 1;
    if (job == 0) {
        /* Solve L * y = b */
        if (nm1 >= 1) {
            for (int k = 0; k < nm1; k++) {
                int l = ipvt[k];
                REAL t = b[l];
                if (l != k) {
                    b[l] = b[k];
                    b[k] = t;
                }
                daxpy(n - (k + 1), t, &a[lda * k + k + 1], 1, &b[k + 1], 1);
            }
        }
        /* Solve U * x = y */
        for (int kb = 0; kb < n; kb++) {
            int k = n - (kb + 1);
            b[k] = b[k] / a[lda * k + k];
            REAL t = -b[k];
            daxpy(k, t, &a[lda * k], 1, &b[0], 1);
        }
    } else {
        /* Transpose solve */
        for (int k = 0; k < n; k++) {
            REAL t = ddot(k, &a[lda * k], 1, &b[0], 1);
            b[k] = (b[k] - t) / a[lda * k + k];
        }
        if (nm1 >= 1) {
            for (int kb = 1; kb < nm1; kb++) {
                int k = n - (kb + 1);
                b[k] += ddot(n - (k + 1), &a[lda * k + k + 1], 1, &b[k + 1], 1);
                int l = ipvt[k];
                if (l != k) {
                    REAL t = b[l];
                    b[l] = b[k];
                    b[k] = t;
                }
            }
        }
    }
}

/* DAXPY: y = y + da * x */
void daxpy(int n, REAL da, REAL dx[], int incx, REAL dy[], int incy) {
    if (n <= 0 || da == ZERO) return;

    if (incx != 1 || incy != 1) {
        int ix = (incx < 0) ? (-n + 1) * incx : 0;
        int iy = (incy < 0) ? (-n + 1) * incy : 0;
        for (int i = 0; i < n; i++) {
            dy[iy] += da * dx[ix];
            ix += incx;
            iy += incy;
        }
        return;
    }

#if defined(ROLLED) || defined(ROLL)
    for (int i = 0; i < n; i++) {
        dy[i] += da * dx[i];
    }
#else
    /* Manual 4-way unrolling */
    int m = n % 4;
    if (m != 0) {
        for (int i = 0; i < m; i++) {
            dy[i] += da * dx[i];
        }
    }
    for (int i = m; i < n; i += 4) {
        dy[i]     += da * dx[i];
        dy[i + 1] += da * dx[i + 1];
        dy[i + 2] += da * dx[i + 2];
        dy[i + 3] += da * dx[i + 3];
    }
#endif
}

/* DDOT: dot product */
REAL ddot(int n, REAL dx[], int incx, REAL dy[], int incy) {
    REAL dtemp = ZERO;
    if (n <= 0) return ZERO;

    if (incx != 1 || incy != 1) {
        int ix = (incx < 0) ? (-n + 1) * incx : 0;
        int iy = (incy < 0) ? (-n + 1) * incy : 0;
        for (int i = 0; i < n; i++) {
            dtemp += dx[ix] * dy[iy];
            ix += incx;
            iy += incy;
        }
        return dtemp;
    }

#if defined(ROLLED) || defined(ROLL)
    for (int i = 0; i < n; i++) {
        dtemp += dx[i] * dy[i];
    }
#else
    int m = n % 4;
    if (m != 0) {
        for (int i = 0; i < m; i++) {
            dtemp += dx[i] * dy[i];
        }
    }
    for (int i = m; i < n; i += 4) {
        dtemp += dx[i] * dy[i] + dx[i + 1] * dy[i + 1] +
                 dx[i + 2] * dy[i + 2] + dx[i + 3] * dy[i + 3];
    }
#endif
    return dtemp;
}

/* DSCAL: scale vector */
void dscal(int n, REAL da, REAL dx[], int incx) {
    if (n <= 0 || incx <= 0) return;

    if (incx != 1) {
        int nincx = n * incx;
        for (int i = 0; i < nincx; i += incx) {
            dx[i] *= da;
        }
        return;
    }

#if defined(ROLLED) || defined(ROLL)
    for (int i = 0; i < n; i++) {
        dx[i] *= da;
    }
#else
    int m = n % 4;
    if (m != 0) {
        for (int i = 0; i < m; i++) {
            dx[i] *= da;
        }
    }
    for (int i = m; i < n; i += 4) {
        dx[i]     *= da;
        dx[i + 1] *= da;
        dx[i + 2] *= da;
        dx[i + 3] *= da;
    }
#endif
}

/* IDAMAX: index of max absolute element */
int idamax(int n, REAL dx[], int incx) {
    if (n < 1 || incx <= 0) return 0;
    if (n == 1) return 0;
    int itemp = 0;

    if (incx != 1) {
        REAL dmax = (REAL)fabs((double)dx[0]);
        int ix = incx;
        for (int i = 1; i < n; i++) {
            REAL cur = (REAL)fabs((double)dx[ix]);
            if (cur > dmax) {
                itemp = i;
                dmax = cur;
            }
            ix += incx;
        }
        return itemp;
    }

    REAL dmax = (REAL)fabs((double)dx[0]);
    for (int i = 1; i < n; i++) {
        REAL cur = (REAL)fabs((double)dx[i]);
        if (cur > dmax) {
            itemp = i;
            dmax = cur;
        }
    }
    return itemp;
}

int main(int argc, char **argv) {
    int n = 500;
    if (argc > 1) {
        n = atoi(argv[1]);
        if (n < 10) n = 500;
    }

    int lda = n + 1; /* Pad leading dimension to eliminate cache bank conflicts */
    size_t mat_size = (size_t)lda * (size_t)n;
    REAL *a = (REAL *)malloc(mat_size * sizeof(REAL));
    REAL *a_orig = (REAL *)malloc(mat_size * sizeof(REAL));
    REAL *b = (REAL *)malloc((size_t)n * sizeof(REAL));
    REAL *b_orig = (REAL *)malloc((size_t)n * sizeof(REAL));
    int *ipvt = (int *)malloc((size_t)n * sizeof(int));

    if (!a || !a_orig || !b || !b_orig || !ipvt) {
        fprintf(stderr, "Allocation failed for N=%d\n", n);
        return 1;
    }

    REAL norma;
    matgen(a, lda, n, b, &norma);

    /* Backup original A and b for verification */
    memcpy(a_orig, a, mat_size * sizeof(REAL));
    memcpy(b_orig, b, (size_t)n * sizeof(REAL));

    int info;
    double t_start = get_time_sec();
    dgefa(a, lda, n, ipvt, &info);
    dgesl(a, lda, n, ipvt, b, 0);
    double t_total = get_time_sec() - t_start;

    if (info != 0) {
        fprintf(stderr, "Singular matrix detected at pivot %d\n", info);
    }

    /* Compute residual: norm(b_orig - A_orig * x) */
    REAL max_resid = ZERO;
    for (int i = 0; i < n; i++) {
        REAL ax_i = ZERO;
        for (int j = 0; j < n; j++) {
            ax_i += a_orig[lda * j + i] * b[j]; /* b currently holds solution x */
        }
        REAL diff = (REAL)fabs((double)(b_orig[i] - ax_i));
        if (diff > max_resid) {
            max_resid = diff;
        }
    }

    double ops = (2.0 / 3.0) * (double)n * (double)n * (double)n + 2.0 * (double)n * (double)n;
    double mflops = (t_total > 0.0) ? (ops * 1e-6 / t_total) : 0.0;

    /* Structured parseable line */
    printf("[LINPACK_RESULT] N=%d Time=%.5fs MFLOPS=%.2f Resid=%.4e Info=%d\n",
           n, t_total, mflops, (double)max_resid, info);

    /* Pure numeric line for quick extraction: <time_sec> <mflops> */
    printf("%.5f %.2f\n", t_total, mflops);

    free(a);
    free(a_orig);
    free(b);
    free(b_orig);
    free(ipvt);

    return 0;
}
