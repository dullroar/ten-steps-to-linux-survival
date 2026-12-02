#include <CUnit/Basic.h>
#include <string.h>

const char *freerdp_version(void);

static void test_version(void) { CU_ASSERT_PTR_NOT_NULL(strstr(freerdp_version(), "stand-in")); }

int main(void)
{
    CU_initialize_registry();
    CU_pSuite s = CU_add_suite("freerdp", NULL, NULL);
    CU_add_test(s, "version", test_version);
    CU_basic_run_tests();
    CU_cleanup_registry();
    return 0;
}
