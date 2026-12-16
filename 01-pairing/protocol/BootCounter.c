#include "stm32f10x.h"
#include "BootCounter.h"
/* Reserve this entire page in BOTH linker configurations.
 * Original drone calibration page 0x0800FC00 is deliberately untouched.
 * 512 boot attempts per key. NEVER erase/reuse this journal with the same key.
 * A torn halfword counts as consumed; only 0xFFFF is unused. Fail closed. */
#ifndef SL_JOURNAL_ADDRESS
#define SL_JOURNAL_ADDRESS 0x0800F800u
#endif
#define JOURNAL ((uintptr_t)SL_JOURNAL_ADDRESS)
uint32_t SL_BootCounterNext(void)
{
    uint32_t i,next=0; FLASH_Status status;
    for(i=0;i<512;i++) {
        if(*(volatile const uint16_t *)(JOURNAL+2*i)!=0xFFFFu) next=i+1;
    }
    if(next>=512) return 0;
    FLASH_Unlock();
    status=FLASH_ProgramHalfWord(JOURNAL+2*next,0);
    FLASH_Lock();
    if(status!=FLASH_COMPLETE || *(volatile const uint16_t *)(JOURNAL+2*next)!=0) return 0;
    return next+1;
}
