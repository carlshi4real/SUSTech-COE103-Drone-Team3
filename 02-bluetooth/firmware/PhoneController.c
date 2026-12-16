#include "stm32f10x.h"
#include "PhoneController.h"
#include "PhoneUART.h"
#include "PhoneConfig.h"
#include "SecureLink.h"
#include "SecureRadio.h"
#include "LinkStatus.h"
#include "ControlMux.h"
#include "PID.h"
#include <string.h>
extern uint8_t RunState,FlyMode;
extern int16_t Throttle;
extern int8_t LH,LV,RH,RV;
extern float BatteryVoltage,Roll,Pitch,Yaw,Height;
extern PID_t HeightRatePID,RollPID,PitchPID,ForwardRatePID,RightRatePID;
static SL_Context phone;
static ControlMux mux;
static SL_Status status;
static uint8_t packet[32],digits,receiving;
static uint32_t frame_start,overflow_seen;
static uint8_t reply[32];
static int nibble(uint8_t b)
{ if(b>='0'&&b<='9') return b-'0'; if(b>='A'&&b<='F') return b-'A'+10; if(b>='a'&&b<='f') return b-'a'+10; return -1; }
static int32_t q(float f,float scale,int32_t low,int32_t high)
{ f*=scale; if(f!=f) return 0; if(f<=low) return low; if(f>=high) return high; return (int32_t)f; }
static void w16(uint8_t *p,int32_t n) { p[0]=(uint8_t)n; p[1]=(uint8_t)((uint32_t)n>>8); }
static void telemetry(void)
{
    uint8_t p[15]={0}; uint32_t h;unsigned i;
    p[0]=FlyMode;p[1]=(uint8_t)(Throttle<0?0:Throttle>100?100:Throttle);
    w16(p+2,q(BatteryVoltage,1000,0,65535)); w16(p+4,q(Roll,10,-32768,32767));
    w16(p+6,q(Pitch,10,-32768,32767));w16(p+8,q(Yaw,10,-32768,32767));
    h=(uint32_t)q(Height,1,-10000000,10000000);
    for(i=0;i<4;i++) p[10+i]=(uint8_t)(h>>(8*i));p[14]=PhoneController_Flags();
    if(SL_DroneTelemetry(&phone,p,reply)) PhoneUART_Send(reply);
}
void PhoneController_Init(uint32_t boot)
{ (void)SL_Init(&phone,PHONE_KEY,boot); }
uint8_t PhoneController_Flags(void)
{ return (uint8_t)(mux.owner|(RunState<<1)|(mux.landing?8:0)); }
int PhoneController_RouteRC(uint8_t p[6])
{ return Mux_Route(&mux,OWNER_RC,p,RunState==0,SecureRadio_Milliseconds); }
void PhoneController_ToggleGround(void)
{ if(Mux_Select(&mux,(uint8_t)!mux.owner,RunState==0,SecureRadio_Milliseconds) && mux.owner==OWNER_BLE) FlyMode=1; }
const char *PhoneController_Status(void)
{ return SL_StatusText(&status,SecureRadio_Milliseconds,phone.ready,phone.bound); }
const char *PhoneController_Fingerprint(void) { return PHONE_FINGERPRINT; }
static int handle(uint8_t out[6])
{
    uint8_t c[6];uint32_t previous=phone.remote_boot;
    int result=SL_DroneReceive(&phone,packet,RunState==0,c,reply);
    if(result==2) {
        if(phone.remote_boot!=previous) status.seen=0;
        PhoneUART_Send(reply);return 0;
    }
    if(result!=1) return 0;
    SL_StatusMark(&status,SecureRadio_Milliseconds);
    result=Mux_Route(&mux,OWNER_BLE,c,RunState==0,SecureRadio_Milliseconds);
    if(c[5]==9 && mux.owner==OWNER_BLE && RunState==0) FlyMode=1;
    telemetry();
    if(!result) return 0;
    memcpy(out,c,6);out[0]=0x10;return 1; /* reply already sent on BLE */
}
int PhoneController_Receive(uint8_t out[6])
{
    uint8_t b;int n;unsigned budget=96;
    if(PhoneUART_Overflows()!=overflow_seen) { overflow_seen=PhoneUART_Overflows();receiving=digits=0; }
    if(receiving && (uint32_t)(SecureRadio_Milliseconds-frame_start)>300u) receiving=digits=0;
    while(budget-- && PhoneUART_Read(&b)) {
        if(b=='[') { receiving=1;digits=0;frame_start=SecureRadio_Milliseconds;memset(packet,0,32);continue; }
        if(!receiving) continue;
        if(b==']') { receiving=0;if(digits==64 && handle(out)) return 1;continue; }
        n=nibble(b);
        if(n<0 || digits>=64) { receiving=0;continue; }
        packet[digits/2]|=(uint8_t)(n<<((digits&1)?0:4));++digits;
    }
    return 0;
}
void PhoneController_Failsafe(void)
{
    if(!Mux_PhoneExpired(&mux,SecureRadio_Milliseconds)) return;
    mux.landing=1;
    if(RunState==1) RunState=0;
    if(RunState!=2) return;
    LH=RH=RV=0;LV=-40;
    HeightRatePID.Target=-20;RollPID.Target=PitchPID.Target=0;
    ForwardRatePID.Target=RightRatePID.Target=0;
}
