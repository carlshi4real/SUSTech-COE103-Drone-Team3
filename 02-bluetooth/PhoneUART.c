#include "stm32f10x.h"
#include "PhoneUART.h"
static volatile uint8_t rx[256],tx[256],rh,rt,th,tt;
static volatile uint32_t overflows;
void PhoneUART_IRQHandler(void)
{
    uint32_t sr=USART1->SR;
    if(sr&(USART_SR_RXNE|USART_SR_ORE|USART_SR_FE|USART_SR_NE)) {
        uint8_t b=(uint8_t)USART1->DR,next=(uint8_t)(rh+1);
        if(sr&(USART_SR_ORE|USART_SR_FE|USART_SR_NE)) ++overflows;
        else if(next!=rt) { rx[rh]=b; rh=next; } else ++overflows;
    }
    if((sr&USART_SR_TXE) && (USART1->CR1&USART_CR1_TXEIE)) {
        if(tt!=th) { USART1->DR=tx[tt]; ++tt; }
        else USART1->CR1&=~USART_CR1_TXEIE;
    }
}
int PhoneUART_Read(uint8_t *byte)
{ if(rt==rh) return 0; *byte=rx[rt]; ++rt; return 1; }
int PhoneUART_Send(const uint8_t p[32])
{
    static const char hex[]="0123456789ABCDEF";
    uint8_t free=(uint8_t)(tt-th-1); unsigned i;
    if(free<66) return 0;
    tx[th]='['; ++th;
    for(i=0;i<32;i++) { tx[th]=(uint8_t)hex[p[i]>>4]; ++th; tx[th]=(uint8_t)hex[p[i]&15]; ++th; }
    tx[th]=']'; ++th;
    USART1->CR1|=USART_CR1_TXEIE; return 1;
}
uint32_t PhoneUART_Overflows(void) { return overflows; }
