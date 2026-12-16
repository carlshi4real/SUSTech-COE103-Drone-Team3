#include "SecureLink.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <limits.h>
static void handshake(SL_Context *r,SL_Context *d)
{
    uint8_t c[6]={0x10,0,0,0,0,0},h[32],w[32],out[6],data[15];
    assert(SL_RemoteBuild(r,c,h));
    assert(SL_DroneReceive(d,h,1,out,w)==2);
    assert(SL_RemoteReceive(r,w,data)==2);
}
int main(void)
{
    SL_Context r,d,other,r2,d2,wrong;
    uint8_t key[16]={1},badkey[16]={2};
    uint8_t c[6]={0x11,20,50,0,0,1},plain[6]={0},p[32],reply[32],bad[32];
    uint8_t tele[15]={7},data[15],hello[32],old[32]; unsigned i;
    assert(!SL_Init(&r,key,0));
    assert(SL_Init(&r,key,1)); assert(SL_Init(&d,key,1));
    assert(SL_RemoteBuild(&r,c,hello));
    assert(!SL_DroneReceive(&d,hello,0,plain,reply)); /* cannot pair while running */
    assert(SL_DroneReceive(&d,hello,1,plain,reply)==2);
    assert(SL_RemoteReceive(&r,reply,data)==2);
    assert(!SL_RemoteReceive(&r,reply,data)); /* duplicate welcome cannot reset */
    assert(SL_RemoteBuild(&r,c,p)); memcpy(old,p,32);
    for(i=0;i<256;i++) { memcpy(bad,p,32); bad[i/8]^=(uint8_t)(1u<<(i%8));
        assert(!SL_DroneReceive(&d,bad,1,plain,reply)); assert(d.rx_sequence==0); }
    assert(SL_DroneReceive(&d,p,1,plain,reply)==1); assert(!memcmp(c,plain,6));
    assert(!SL_DroneReceive(&d,p,1,plain,reply)); /* replay */
    assert(SL_DroneReceive(&d,hello,1,plain,reply)==2); assert(d.rx_sequence==1);
    assert(!SL_DroneReceive(&d,p,1,plain,reply)); /* hello did not reset replay window */
    assert(SL_DroneTelemetry(&d,tele,reply)); assert(!SL_DroneTelemetry(&d,tele,bad));
    assert(SL_RemoteReceive(&r,reply,data)==1); assert(!memcmp(data,tele,15));
    assert(!SL_RemoteReceive(&r,reply,data));
    /* Wrong pair cannot even complete the handshake. */
    assert(SL_Init(&other,badkey,1)); assert(SL_RemoteBuild(&other,c,p));
    assert(!SL_DroneReceive(&d,p,1,plain,reply));
    assert(SL_Init(&wrong,badkey,1)); assert(!SL_DroneReceive(&wrong,hello,1,plain,reply));
    /* Landing keeps session and sequence; control continues without handshake. */
    assert(SL_RemoteBuild(&r,c,p)); assert(SL_DroneReceive(&d,p,1,plain,reply)==1);
    assert(SL_RemoteBuild(&r,c,p)); assert(SL_DroneReceive(&d,p,0,plain,reply)==1);
    /* Loss/gaps are allowed; no lock-step ACK round trip for normal control. */
    assert(SL_RemoteBuild(&r,c,p)); assert(SL_RemoteBuild(&r,c,p));
    assert(SL_DroneReceive(&d,p,0,plain,reply)==1);
    /* Remote reboot: fresh persistent boot, no handover while running. */
    assert(SL_Init(&r2,key,2)); assert(SL_RemoteBuild(&r2,c,p));
    assert(!SL_DroneReceive(&d,p,0,plain,reply));
    assert(SL_DroneReceive(&d,p,1,plain,reply)==2);
    assert(SL_RemoteReceive(&r2,reply,data)==2);
    assert(!SL_DroneReceive(&d,hello,1,plain,reply)); /* cannot downgrade remote boot */
    assert(!SL_DroneReceive(&d,old,1,plain,reply));
    assert(SL_RemoteBuild(&r2,c,p)); assert(SL_DroneReceive(&d,p,1,plain,reply)==1);
    /* Drone reboot: previous encrypted flight commands cannot be replayed. */
    assert(SL_Init(&d2,key,2)); assert(!SL_DroneReceive(&d2,p,1,plain,reply));
    assert(SL_Init(&r2,key,3)); handshake(&r2,&d2);
    assert(!SL_DroneReceive(&d2,old,1,plain,reply));
    /* Sequence cannot wrap and bad input never generates a control packet. */
    c[1]=127; assert(!SL_RemoteBuild(&r2,c,p)); c[1]=0;
    r2.tx_sequence=UINT32_MAX; assert(!SL_RemoteBuild(&r2,c,p));
    puts("PASS: handshake, wrong key, 256 bit flips, replay, landing, gaps, both reboot paths, sequence exhaustion");
    return 0;
}
