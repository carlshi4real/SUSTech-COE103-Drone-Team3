#include "LinkStatus.h"
void SL_StatusMark(SL_Status *s, uint32_t now) { s->last=now; s->seen=1; }
const char *SL_StatusText(const SL_Status *s,uint32_t now,int ready,int bound)
{
    uint32_t age;
    if(!ready) return "ERROR";
    if(!bound) return "WAIT";
    if(!s->seen) return "SESSION";
    age=now-s->last;
    if(age>=3000u) return "LOST";
    if(age>=500u) return "STALE";
    return "LIVE";
}
