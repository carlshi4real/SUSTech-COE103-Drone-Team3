#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "mocks/stm32f10x.h"
static uint16_t flash[512];
static int failure,locked=1;
#define SL_JOURNAL_ADDRESS ((uintptr_t)flash)
#include "../protocol-认证与加密/BootCounter.c"
void FLASH_Unlock(void) { assert(locked); locked=0; }
void FLASH_Lock(void) { assert(!locked); locked=1; }
FLASH_Status FLASH_ProgramHalfWord(uintptr_t a,uint16_t value)
{
    uint16_t *p=(uint16_t *)a;
    assert(!locked && p>=flash && p<flash+512 && *p==0xffff);
    if(failure==1) return FLASH_ERROR;
    if(failure==2) { *p=0xfffe; return FLASH_ERROR; }
    *p &= value; return FLASH_COMPLETE;
}
int main(void)
{
    unsigned i;
    memset(flash,0xff,sizeof(flash));
    for(i=1;i<=512;i++) assert(SL_BootCounterNext()==i);
    assert(!SL_BootCounterNext()); assert(locked);
    memset(flash,0xff,sizeof(flash)); flash[4]=0xfffe;
    assert(SL_BootCounterNext()==6); /* skip every earlier hole */
    failure=1; assert(!SL_BootCounterNext()); assert(locked);
    failure=0; assert(SL_BootCounterNext()==7);
    failure=2; assert(!SL_BootCounterNext()); assert(locked);
    failure=0; assert(SL_BootCounterNext()==9); /* torn slot consumed */
    puts("PASS: boot journal, 512 allocations, exhaustion, holes, flash failure, torn write");
    return 0;
}
