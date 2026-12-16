#ifndef PHONE_CONTROLLER_H
#define PHONE_CONTROLLER_H
#include <stdint.h>
void PhoneController_Init(uint32_t boot);
int PhoneController_Receive(uint8_t legacy[6]);
int PhoneController_RouteRC(uint8_t legacy[6]);
void PhoneController_ToggleGround(void);
void PhoneController_Failsafe(void);
const char *PhoneController_Status(void);
const char *PhoneController_Fingerprint(void);
uint8_t PhoneController_Flags(void);
#endif
