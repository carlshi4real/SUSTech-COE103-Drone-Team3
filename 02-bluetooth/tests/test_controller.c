#include "SecureLink.h"
#include "PhoneController.h"
#include "PhoneConfig.h"
#include "PID.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
uint8_t RunState,FlyMode=1;
int16_t Throttle;
int8_t LH,LV,RH,RV;
float BatteryVoltage=3.9f,Roll,Pitch,Yaw,Height;
PID_t HeightRatePID,RollPID,PitchPID,ForwardRatePID,RightRatePID;
volatile uint32_t SecureRadio_Milliseconds;
static uint8_t wire[512],response[32];static unsigned head,tail;
static uint32_t overflow;
const char *SecureRadio_StatusText(void){return "RC";}
int PhoneUART_Read(uint8_t *b){if(tail==head)return 0;*b=wire[tail++];return 1;}
int PhoneUART_Send(const uint8_t *p){memcpy(response,p,32);return 1;}
uint32_t PhoneUART_Overflows(void){return overflow;}
static void feed(const uint8_t packet[32])
{
 static const char hex[]="0123456789ABCDEF";unsigned i;
 head=tail=0;wire[head++]='[';
 for(i=0;i<32;i++){wire[head++]=hex[packet[i]>>4];wire[head++]=hex[packet[i]&15];}wire[head++]=']';
}
int main(void)
{
 SL_Context remote;uint8_t p[32],c[6]={0x11,0,0,0,0,0},out[6],data[15];
 PhoneController_Init(9);assert(SL_Init(&remote,PHONE_KEY,7));
 SL_RemoteBuild(&remote,c,p);feed(p);assert(!PhoneController_Receive(out));
 assert(SL_RemoteReceive(&remote,response,data)==2);
 c[5]=9;SL_RemoteBuild(&remote,c,p);feed(p);assert(!PhoneController_Receive(out));assert(PhoneController_Flags()&1);
 assert(SL_RemoteReceive(&remote,response,data)==1);assert(data[14]&1);
 c[5]=0;c[2]=20;SL_RemoteBuild(&remote,c,p);feed(p);assert(PhoneController_Receive(out));assert(out[0]==0x10&&out[2]==20);
 feed(p);assert(!PhoneController_Receive(out));
 p[12]^=1;feed(p);assert(!PhoneController_Receive(out));p[12]^=1;
 /* A stale partial frame cannot execute after timeout. */
 SL_RemoteBuild(&remote,c,p);feed(p);head=20;assert(!PhoneController_Receive(out));
 SecureRadio_Milliseconds=301;head=66;assert(!PhoneController_Receive(out));
 feed(p);++overflow;assert(PhoneController_Receive(out));
 /* Overflow resync and long/invalid frames do not corrupt memory. */
 memset(wire,'F',sizeof(wire));wire[0]='[';head=sizeof(wire);tail=0;
 while(tail<head)assert(!PhoneController_Receive(out));
 RunState=2;SecureRadio_Milliseconds=1000;PhoneController_Failsafe();
 assert(HeightRatePID.Target==-20&&LV==-40&&LH==0&&RH==0&&RV==0);
 assert(PhoneController_Flags()&8);
 c[2]=0;c[5]=12;assert(PhoneController_RouteRC(c));assert(!(PhoneController_Flags()&1));
 puts("PASS: authenticated BLE framing, telemetry, replay/tamper, timeout/overflow, landing failsafe, RC takeover");
}
