#include "stm32f10x.h"
#include "NRF24L01.h"
#include "SecureLink.h"
#include "SecureRadio.h"
#include "BootCounter.h"
#include "PairConfig.h"
#include "LinkStatus.h"
#include "PhoneController.h"
#include <string.h>

static SL_Context link_state;
volatile uint32_t SecureRadio_MaxCycles;
volatile uint32_t SecureRadio_Milliseconds;
static SL_Status auth_status;
uint32_t SecureRadio_BootEpoch(void) { return link_state.local_boot; }
void SecureRadio_Tick(void) { ++SecureRadio_Milliseconds; }
const char *SecureRadio_StatusText(void)
{ return SL_StatusText(&auth_status,SecureRadio_Milliseconds,link_state.ready,link_state.bound); }
#define REG32(a) (*(volatile uint32_t *)(a))
static uint32_t cycles(void) { return REG32(0xE0001004u); }
static void profile(uint32_t start)
{ uint32_t elapsed=cycles()-start; if(elapsed>SecureRadio_MaxCycles) SecureRadio_MaxCycles=elapsed; }
#if SL_IS_DRONE
static void put16(uint8_t *p,int32_t n) { p[0]=(uint8_t)n; p[1]=(uint8_t)((uint32_t)n>>8); }
static void put32(uint8_t *p,int32_t n)
{ unsigned i; for(i=0;i<4;i++) p[i]=(uint8_t)((uint32_t)n>>(8*i)); }
static int32_t quantize(float v,float scale,int32_t low,int32_t high)
{ v*=scale; if(v!=v) return 0; if(v<=(float)low) return low; if(v>=(float)high) return high; return (int32_t)v; }
#else
static int16_t signed16(const uint8_t *p)
{ return (int16_t)((uint16_t)p[0]|((uint16_t)p[1]<<8)); }
static int32_t signed32(const uint8_t *p)
{ return (int32_t)((uint32_t)p[0]|((uint32_t)p[1]<<8)|((uint32_t)p[2]<<16)|((uint32_t)p[3]<<24)); }
#endif
int SecureRadio_Init(void)
{
    uint32_t boot=SL_BootCounterNext();
    if(!SL_Init(&link_state,SL_PAIR_KEY,boot)) return 0;
    auth_status.seen=0;
    memcpy(NRF24L01_TxAddress,SL_PAIR_ADDRESS,5);
    memcpy(NRF24L01_RxAddress,SL_PAIR_ADDRESS,5);
    NRF24L01_UpdateRxAddress();
    /* DWT profiling only; no IRQ masking and no flash writes per control packet. */
    REG32(0xE000EDFCu)|=1u<<24;
    REG32(0xE0001000u)|=1;
    return 1;
}
#if SL_IS_DRONE
extern uint8_t RunState,FlyMode;
extern int16_t Throttle;
extern float BatteryVoltage,Roll,Pitch,Yaw,Height;
int SecureRadio_AcceptControl(void)
{
    uint8_t control[6],reply[32]; uint32_t start=cycles();
    uint32_t previous_boot=link_state.remote_boot;
    int result=SL_DroneReceive(&link_state,NRF24L01_RxPacket,RunState==0,control,reply);
    profile(start);
    if(result==2) {
        if(previous_boot!=link_state.remote_boot) auth_status.seen=0;
        memcpy(NRF24L01_TxPacket,reply,32); NRF24L01_Send();
    }
    if(result!=1) return 0;
    SL_StatusMark(&auth_status,SecureRadio_Milliseconds);
    memcpy(NRF24L01_RxPacket,control,6); return 1;
}
void SecureRadio_SendTelemetry(void)
{
    uint8_t p[15]={0}; uint32_t start=cycles();
    p[0]=FlyMode; p[1]=(uint8_t)(Throttle<0?0:(Throttle>100?100:Throttle));
    put16(p+2,quantize(BatteryVoltage,1000,0,65535));
    put16(p+4,quantize(Roll,10,-32768,32767));
    put16(p+6,quantize(Pitch,10,-32768,32767));
    put16(p+8,quantize(Yaw,10,-32768,32767));
    put32(p+10,quantize(Height,1,-10000000,10000000));
    p[14]=PhoneController_Flags();
    if(SL_DroneTelemetry(&link_state,p,NRF24L01_TxPacket)) { profile(start); NRF24L01_Send(); }
}
#else
static uint8_t telemetry_pending;
static uint8_t telemetry[15];
int SecureRadio_PrepareControl(void)
{
    uint8_t legacy[6]; uint32_t start=cycles(); int result;
    memcpy(legacy,NRF24L01_TxPacket,6);
    result=SL_RemoteBuild(&link_state,legacy,NRF24L01_TxPacket);
    profile(start); return result;
}
void SecureRadio_PollRemote(void)
{
    uint8_t p[15]; uint32_t start;
    if(NRF24L01_Receive()!=1) return;
    start=cycles();
    if(SL_RemoteReceive(&link_state,NRF24L01_RxPacket,p)==1) {
        memcpy(telemetry,p,15); telemetry_pending=1;
        SL_StatusMark(&auth_status,SecureRadio_Milliseconds);
    }
    profile(start);
}
int SecureRadio_TakeTelemetry(void)
{
    uint8_t *p=NRF24L01_RxPacket; float value; int16_t throttle;
    if(!telemetry_pending) return 0;
    telemetry_pending=0;
    p[0]=0x12; p[1]=telemetry[0]; throttle=telemetry[1]; memcpy(p+2,&throttle,2);
    value=((uint16_t)telemetry[2]|((uint16_t)telemetry[3]<<8))/1000.0f; memcpy(p+4,&value,4);
    value=signed16(telemetry+4)/10.0f; memcpy(p+8,&value,4);
    value=signed16(telemetry+6)/10.0f; memcpy(p+12,&value,4);
    value=signed16(telemetry+8)/10.0f; memcpy(p+16,&value,4);
    value=(float)signed32(telemetry+10); memcpy(p+20,&value,4);
    return 1;
}
#endif
