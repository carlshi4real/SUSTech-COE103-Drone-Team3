#ifndef TEST_STM32_H
#define TEST_STM32_H
#include <stdint.h>
typedef enum { FLASH_COMPLETE=0, FLASH_ERROR=1 } FLASH_Status;
void FLASH_Unlock(void);
void FLASH_Lock(void);
FLASH_Status FLASH_ProgramHalfWord(uintptr_t address,uint16_t value);
#endif
