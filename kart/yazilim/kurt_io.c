/* KURT-IO kartı iç yazılımı. ATmega328P, 3,3 V, 8 MHz iç osilatör.
 * Her 200 ms'de RS-485'ten bir satır yollar, bilgisayardan bir şey beklemez:
 *   $K,sıra,darbe,x,y,z,durum*CC
 *   darbe: açılıştan beri sayılan Geiger darbesi (0-65535, sonra başa döner)
 *   x y z: ivme, mg      durum: 0 düz, 1 devrik (60 dereceden çok, 1 s), 9 eğim sensörü arızalı
 *   CC: '$' ile '*' arasındaki baytların XOR'u */
#define F_CPU 8000000UL
#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/wdt.h>
#include <util/atomic.h>
#include <stdlib.h>
#include <string.h>
#define ADRES 0x18

static volatile uint16_t darbe;
static volatile uint8_t tik;
ISR(INT1_vect) { darbe++; }
ISR(TIMER1_COMPA_vect) { tik++; }

/* I2C: her beklemenin sınırı var, sensör koparsa program takılmaz */
static uint8_t bekle(void) { uint16_t n = 4000; while (!(TWCR & (1 << TWINT))) if (!--n) return 0; return 1; }
static uint8_t basla(uint8_t a) {
  TWCR = (1 << TWINT) | (1 << TWSTA) | (1 << TWEN); if (!bekle()) return 0;
  TWDR = a; TWCR = (1 << TWINT) | (1 << TWEN); if (!bekle()) return 0;
  uint8_t s = TWSR & 0xF8; return s == 0x18 || s == 0x40; }
static uint8_t yaz(uint8_t b) { TWDR = b; TWCR = (1 << TWINT) | (1 << TWEN); return bekle() && (TWSR & 0xF8) == 0x28; }
static void bitir(void) { TWCR = (1 << TWINT) | (1 << TWSTO) | (1 << TWEN); uint16_t n = 4000; while ((TWCR & (1 << TWSTO)) && --n) ; if (!n) TWCR = 0; }
static uint8_t kay(uint8_t r, uint8_t d) { uint8_t t = basla(ADRES << 1) && yaz(r) && yaz(d); bitir(); return t; }
static uint8_t oku(uint8_t r, uint8_t *b, uint8_t n) {
  uint8_t t = basla(ADRES << 1) && yaz(r | 0x80) && basla(ADRES << 1 | 1);
  while (t && n--) { TWCR = (1 << TWINT) | (1 << TWEN) | (n ? 1 << TWEA : 0); if ((t = bekle())) *b++ = TWDR; }
  bitir(); return t; }

static void yolla(const char *s) {
  PORTD |= 1 << PD4;                                   /* hatta konuş */
  for (; *s; s++) { while (!(UCSR0A & (1 << UDRE0))) ; UCSR0A |= 1 << TXC0; UDR0 = *s; }
  while (!(UCSR0A & (1 << TXC0))) ;
  PORTD &= ~(1 << PD4); }                              /* hattı bırak */
static char *ekle(char *p, int32_t n) { ltoa(n, p, 10); p += strlen(p); *p++ = ','; return p; }

int main(void) {
  MCUSR = 0; wdt_enable(WDTO_500MS);
  DDRD = (1 << PD1) | (1 << PD4) | (1 << PD5); PORTB = 0x07; PORTC = 0x0F; PORTD = 0xC0;
  UBRR0 = 25; UCSR0A = 1 << U2X0; UCSR0B = 1 << TXEN0; UCSR0C = (1 << UCSZ01) | (1 << UCSZ00);   /* 38400 */
  EICRA = 1 << ISC11; EIMSK = 1 << INT1;                /* PD3 düşen kenar */
  TCCR1B = (1 << WGM12) | (1 << CS11) | (1 << CS10); OCR1A = 24999; TIMSK1 = 1 << OCIE1A;        /* 5 Hz */
  TWBR = 32; sei();                                     /* 100 kHz */
  uint8_t son = 0, sayac = 0, devrik = 0, hazir = 0; char m[48];
  for (;;) {
    wdt_reset(); if (tik == son) continue; son = tik;
    uint8_t b[6], d = 9; int16_t x = 0, y = 0, z = 0;
    if (!hazir) { uint8_t w = 0; hazir = oku(0x0F, &w, 1) && w == 0x33 && kay(0x20, 0x47) && kay(0x23, 0x98); }  /* 50 Hz, +-4 g */
    else if ((hazir = oku(0x28, b, 6))) {
      x = (int16_t)(b[1] << 8 | b[0]) / 16 * 2; y = (int16_t)(b[3] << 8 | b[2]) / 16 * 2; z = (int16_t)(b[5] << 8 | b[4]) / 16 * 2;
      int32_t k = (int32_t)x * x + (int32_t)y * y + (int32_t)z * z;
      /* cos(60) = 1/2: z*2 < |a| ise 60 dereceden çok yatık. Sarsıntıda (0,7-1,3 g dışı) karar değişmez. */
      if (k > 490000 && k < 1690000) { if (z <= 0 || 4 * (int32_t)z * z < k) { if (devrik < 5) devrik++; } else devrik = 0; }
      d = devrik >= 5; }
    else devrik = 0;
    uint16_t n; ATOMIC_BLOCK(ATOMIC_RESTORESTATE) n = darbe;
    char *p = m; *p++ = '$'; *p++ = 'K'; *p++ = ',';
    p = ekle(p, sayac++); p = ekle(p, n); p = ekle(p, x); p = ekle(p, y); p = ekle(p, z); *p++ = '0' + d;
    uint8_t c = 0; for (char *q = m + 1; q < p; q++) c ^= *q;
    *p++ = '*'; *p++ = "0123456789ABCDEF"[c >> 4]; *p++ = "0123456789ABCDEF"[c & 15]; *p++ = '\r'; *p++ = '\n'; *p = 0;
    yolla(m); if (sayac & 1) PORTD |= 1 << PD5; else PORTD &= ~(1 << PD5); }
}
