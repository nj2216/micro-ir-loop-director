#define TYPE double
#define ALIGNMENT 32
#include "tests.h"
#define TESTS 0x3FFFF

#include "types.h"

int dummy(TYPE a[LEN], TYPE b[LEN], TYPE c[LEN], TYPE d[LEN], TYPE e[LEN], TYPE aa[LEN2][LEN2], TYPE bb[LEN2][LEN2], TYPE cc[LEN2][LEN2], TYPE s) {
    return 0;
}

#include "tsc.inc"
