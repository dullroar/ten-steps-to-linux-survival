#include <openssl/crypto.h>
#include <stdio.h>

/* The library half of the stand-in: xfreerdp cannot print its version without it. */
const char *freerdp_version(void)
{
    static char buf[128];
    snprintf(buf, sizeof buf, "FreeRDP stand-in 1.1.0 (%s)", OpenSSL_version(OPENSSL_VERSION));
    return buf;
}
