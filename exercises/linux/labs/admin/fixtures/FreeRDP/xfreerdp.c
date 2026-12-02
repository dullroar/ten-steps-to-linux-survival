#include <stdio.h>
#include <string.h>

const char *freerdp_version(void);

int main(int argc, char **argv)
{
    if (argc > 1 && strcmp(argv[1], "--version") == 0) {
        printf("xfreerdp: %s\n", freerdp_version());
        return 0;
    }
    fprintf(stderr, "usage: xfreerdp --version (this is a stand-in for the real client)\n");
    return 1;
}
