#ifndef SL_LINK_STATUS_H
#define SL_LINK_STATUS_H
#include <stdint.h>
typedef struct { uint32_t last; uint8_t seen; } SL_Status;
void SL_StatusMark(SL_Status *s, uint32_t now);
const char *SL_StatusText(const SL_Status *s, uint32_t now, int ready, int bound);
#endif
