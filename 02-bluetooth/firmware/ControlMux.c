#include "ControlMux.h"
static int neutral(const uint8_t *p)
{ return !p[1] && !p[2] && !p[3] && !p[4]; }
int Mux_Select(ControlMux *m,uint8_t owner,int stopped,uint32_t now)
{
    if(!stopped || owner>OWNER_BLE) return 0;
    m->owner=owner; m->landing=0; m->last_phone=now; return 1;
}
int Mux_Route(ControlMux *m,uint8_t source,uint8_t p[6],int stopped,uint32_t now)
{
    if(source==OWNER_BLE) {
        /* Ground-only ownership, release and arming; no flash trim commands. */
        if(p[5]==9) { if(neutral(p)) Mux_Select(m,OWNER_BLE,stopped,now); return 0; }
        if(p[5]==10) { if(neutral(p)) Mux_Select(m,OWNER_RC,stopped,now); return 0; }
        if(m->owner!=OWNER_BLE) return 0;
        if((int8_t)p[1]<-30 || (int8_t)p[1]>30 || (int8_t)p[2]<-40 || (int8_t)p[2]>40 ||
           (int8_t)p[3]<-20 || (int8_t)p[3]>20 || (int8_t)p[4]<-20 || (int8_t)p[4]>20) return 0;
        if(p[5]==1 && (!stopped || !neutral(p) || m->landing)) return 0;
        if(p[5]!=0 && p[5]!=1 && p[5]!=2 && p[5]!=11) return 0;
        m->last_phone=now;
        if(p[5]==11) { m->landing=1; return 0; }
        if(m->landing && !stopped && p[5]!=2) return 0;
        if(stopped && m->landing) return 0; /* require explicit ground reselect */
        return 1;
    }
    /* Existing RC K2 keeps its emergency motor-stop meaning. K12 with
       centered sticks is explicit RC takeover (including while airborne). */
    if(p[5]==2 || (p[5]==12 && neutral(p))) {
        m->owner=OWNER_RC; m->landing=0;
        if(p[5]==12) p[5]=0;
        return 1;
    }
    return m->owner==OWNER_RC;
}
int Mux_PhoneExpired(const ControlMux *m,uint32_t now)
{ return m->owner==OWNER_BLE && (m->landing || (uint32_t)(now-m->last_phone)>=500u); }
