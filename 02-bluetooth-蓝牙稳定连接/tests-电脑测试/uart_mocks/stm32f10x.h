#include <stdint.h>
typedef struct { uint32_t SR,DR,CR1; } UART_Mock;
extern UART_Mock uart;
#define USART1 (&uart)
#define USART_SR_RXNE (1u<<5)
#define USART_SR_ORE (1u<<3)
#define USART_SR_FE (1u<<1)
#define USART_SR_NE (1u<<2)
#define USART_SR_TXE (1u<<7)
#define USART_CR1_TXEIE (1u<<7)
