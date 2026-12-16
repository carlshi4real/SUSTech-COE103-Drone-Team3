#ifndef SECURE_RADIO_H
#define SECURE_RADIO_H
#include <stdint.h>
int SecureRadio_Init(void);
uint32_t SecureRadio_BootEpoch(void);
int SecureRadio_AcceptControl(void);
void SecureRadio_SendTelemetry(void);
int SecureRadio_PrepareControl(void);
void SecureRadio_PollRemote(void);
int SecureRadio_TakeTelemetry(void);
extern volatile uint32_t SecureRadio_MaxCycles;
extern volatile uint32_t SecureRadio_Milliseconds;
void SecureRadio_Tick(void);
const char *SecureRadio_StatusText(void);
#endif
