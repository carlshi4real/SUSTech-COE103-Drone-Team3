#include "ControlMux.h"
#include <assert.h>
#include <stdio.h>
int main(void)
{
    ControlMux m={0}; uint8_t c[6]={0x11,0,0,0,0,9};
    assert(!Mux_Route(&m,OWNER_BLE,c,0,0));assert(m.owner==OWNER_RC);
    assert(!Mux_Route(&m,OWNER_BLE,c,1,10));assert(m.owner==OWNER_BLE);
    c[5]=0;assert(!Mux_Route(&m,OWNER_RC,c,0,20));
    assert(Mux_Route(&m,OWNER_BLE,c,1,30));assert(!Mux_PhoneExpired(&m,529));assert(Mux_PhoneExpired(&m,530));
    c[1]=31;assert(!Mux_Route(&m,OWNER_BLE,c,0,530));assert(m.last_phone==30);c[1]=0;
    c[5]=1;assert(Mux_Route(&m,OWNER_BLE,c,1,40));assert(!Mux_Route(&m,OWNER_BLE,c,0,50));
    c[2]=10;assert(!Mux_Route(&m,OWNER_BLE,c,1,50));c[2]=0;
    c[5]=11;assert(!Mux_Route(&m,OWNER_BLE,c,0,60));assert(Mux_PhoneExpired(&m,60));
    c[5]=0;assert(!Mux_Route(&m,OWNER_BLE,c,0,70));assert(!Mux_Route(&m,OWNER_BLE,c,1,70));
    c[5]=9;Mux_Route(&m,OWNER_BLE,c,1,80);assert(!m.landing);
    c[5]=10;Mux_Route(&m,OWNER_BLE,c,0,90);assert(m.owner==OWNER_BLE);
    c[5]=12;c[1]=1;assert(!Mux_Route(&m,OWNER_RC,c,0,100));c[1]=0;
    assert(Mux_Route(&m,OWNER_RC,c,0,110));assert(m.owner==OWNER_RC && c[5]==0);
    c[5]=9;Mux_Route(&m,OWNER_BLE,c,1,120);c[5]=2;assert(Mux_Route(&m,OWNER_RC,c,0,130));assert(m.owner==OWNER_RC);
    assert(!Mux_Select(&m,OWNER_BLE,0,140));
    m.owner=OWNER_BLE;m.landing=0;m.last_phone=0xfffffff0u;assert(!Mux_PhoneExpired(&m,20));
    puts("PASS: ownership, neutral arming, limits, timeout, landing latch, K12 takeover, K2 stop, clock wrap");
}
