#ifndef PHONE_UART_H
#define PHONE_UART_H
#include <stdint.h>
void PhoneUART_IRQHandler(void);
int PhoneUART_Read(uint8_t *byte);
int PhoneUART_Send(const uint8_t packet[32]);
uint32_t PhoneUART_Overflows(void);
#endif
