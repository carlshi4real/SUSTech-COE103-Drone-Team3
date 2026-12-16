#ifndef PHONE_CONTROL_MUX_H
#define PHONE_CONTROL_MUX_H
#include <stdint.h>
#define OWNER_RC 0
#define OWNER_BLE 1
typedef struct { uint8_t owner,landing; uint32_t last_phone; } ControlMux;
int Mux_Select(ControlMux *m,uint8_t owner,int stopped,uint32_t now);
/* 1: pass control; 0: accepted as management/status only, or ignored. */
int Mux_Route(ControlMux *m,uint8_t source,uint8_t control[6],int stopped,uint32_t now);
int Mux_PhoneExpired(const ControlMux *m,uint32_t now);
#endif
