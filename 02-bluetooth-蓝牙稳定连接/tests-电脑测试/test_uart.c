#include "stm32f10x.h"
#include "PhoneUART.h"
#include <assert.h>
#include <string.h>
#include <stdio.h>
UART_Mock uart;
static void rx(uint8_t byte) { uart.DR=byte;uart.SR=USART_SR_RXNE;PhoneUART_IRQHandler();uart.SR=0; }
int main(void)
{
 uint8_t p[32],b;unsigned i,count=0;char out[256];
 for(i=0;i<32;i++)p[i]=(uint8_t)i;
 assert(PhoneUART_Send(p));assert(PhoneUART_Send(p));assert(PhoneUART_Send(p));assert(!PhoneUART_Send(p));
 while(uart.CR1&USART_CR1_TXEIE) {
  uart.SR=USART_SR_TXE;
  PhoneUART_IRQHandler();if(uart.CR1&USART_CR1_TXEIE)out[count++]=(char)uart.DR;
 }
 assert(count==198);assert(!memcmp(out,"[000102030405060708090A0B0C0D0E0F101112131415161718191A1B1C1D1E1F]",66));
 assert(PhoneUART_Send(p));
 for(i=0;i<256;i++)rx((uint8_t)i);
 assert(PhoneUART_Overflows()==1);
 for(i=0;i<255;i++){assert(PhoneUART_Read(&b));assert(b==(uint8_t)i);}assert(!PhoneUART_Read(&b));
 uart.SR=USART_SR_FE|USART_SR_RXNE;uart.DR=12;PhoneUART_IRQHandler();assert(PhoneUART_Overflows()==2);assert(!PhoneUART_Read(&b));
 puts("PASS: nonblocking UART frames, ring capacity/wrap, RX overflow and framing errors");
}
