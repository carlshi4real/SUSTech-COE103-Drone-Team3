#include "LinkStatus.h"
#include <assert.h>
#include <string.h>
#include <stdio.h>
int main(void)
{
    SL_Status s={0,0};
    assert(!strcmp(SL_StatusText(&s,0,0,0),"ERROR"));
    assert(!strcmp(SL_StatusText(&s,0,1,0),"WAIT"));
    assert(!strcmp(SL_StatusText(&s,100,1,1),"SESSION"));
    SL_StatusMark(&s,200);
    assert(!strcmp(SL_StatusText(&s,699,1,1),"LIVE"));
    assert(!strcmp(SL_StatusText(&s,700,1,1),"STALE"));
    assert(!strcmp(SL_StatusText(&s,3199,1,1),"STALE"));
    assert(!strcmp(SL_StatusText(&s,3200,1,1),"LOST"));
    SL_StatusMark(&s,0xfffffff0u);
    assert(!strcmp(SL_StatusText(&s,20,1,1),"LIVE"));
    assert(!strcmp(SL_StatusText(&s,0x200,1,1),"STALE"));
    puts("PASS: ERROR/WAIT/SESSION/LIVE/STALE/LOST and millisecond wraparound");
    return 0;
}
