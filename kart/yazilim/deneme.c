/* Sanal deneme: simavr üstünde kart, sahte LIS3DH ve sahte Geiger darbeleri. */
#include <simavr/sim_avr.h>
#include <simavr/sim_elf.h>
#include <simavr/sim_io.h>
#include <simavr/sim_cycle_timers.h>
#include <simavr/avr_uart.h>
#include <simavr/avr_ioport.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static uint8_t R[128]={[0x0F]=0x33};static int kayit=-1,var=1;static char s[80];static int n,hata,satir,ln;
static void eg(int x,int y,int z){int v[3]={x,y,z};for(int i=0;i<3;i++){int q=v[i]/2*16;R[0x28+2*i]=q;R[0x29+2*i]=q>>8;}}
/* I2C çevre birimi, veri kitabındaki durum kodlarıyla. simavr'ınki kesmesiz (yoklamalı) kullanımda TWINT'i silmiyor. */
enum{CR=0xBC,DR=0xBB,SR=0xB9};static int asama;/* 0 boş 1 başladı 2 yazma 3 okuma */
static avr_cycle_count_t bit(avr_t*A,avr_cycle_count_t w,void*p){A->data[CR]|=0x80;return 0;}
static void twcr(avr_t*A,avr_io_addr_t ad,uint8_t v,void*p){A->data[CR]=v&0x7F;if(!(v&4)){asama=0;return;}if(!(v&0x80))return;
 if(v&0x10){asama=0;A->data[SR]=0xF8;A->data[CR]=v&0x6F;return;}
 int st=0xF8,us=100;
 if(v&0x20){st=asama?0x10:0x08;asama=1;us=10;}
 else if(asama==1){uint8_t x=A->data[DR];int ack=var&&(x>>1)==0x18;asama=(x&1)?3:2;st=(x&1)?(ack?0x40:0x48):(ack?0x18:0x20);if(!(x&1))kayit=-1;}
 else if(asama==2){uint8_t x=A->data[DR];if(kayit<0)kayit=x&127;else R[kayit++&127]=x;st=var?0x28:0x30;}
 else if(asama==3){A->data[DR]=var?R[kayit++&127]:0xFF;st=(v&0x40)?0x50:0x58;}
 A->data[SR]=st;avr_cycle_timer_register_usec(A,us,bit,0);}
static int son[7];
static void ua(avr_irq_t*i,uint32_t v,void*p){if(v=='\n'){s[n]=0;n=0;unsigned c;uint8_t x=0;char*y=strchr(s,'*');satir++;
  if(!y||sscanf(y+1,"%x",&c)!=1){hata++;return;}for(char*q=s+1;q<y;q++)x^=*q;if(x!=c)hata++;
  sscanf(s,"$K,%d,%d,%d,%d,%d,%d",son,son+1,son+2,son+3,son+4,son+5);}else if(v!='\r'&&n<79)s[n++]=v;}
int main(int c,char**a){elf_firmware_t f={0};elf_read_firmware(a[1],&f);avr_t*A=avr_make_mcu_by_name("atmega328p");avr_init(A);A->frequency=8000000;avr_load_firmware(A,&f);A->frequency=8000000;
 uint32_t fl=0;avr_ioctl(A,AVR_IOCTL_UART_GET_FLAGS('0'),&fl);fl&=~(AVR_UART_FLAG_STDIO|AVR_UART_FLAG_POLL_SLEEP);avr_ioctl(A,AVR_IOCTL_UART_SET_FLAGS('0'),&fl);
 avr_irq_register_notify(avr_io_getirq(A,AVR_IOCTL_UART_GETIRQ('0'),UART_IRQ_OUTPUT),ua,0);
 int o=AVR_DATA_TO_IO(CR);A->io[o].w.c=twcr;A->io[o].w.param=0;A->io[o].irq=0;
 avr_irq_t*pd=avr_io_getirq(A,AVR_IOCTL_IOPORT_GETIRQ('D'),3);avr_raise_irq(pd,1);
 struct{const char*ad;int x,y,z,var,bek;}T[]={{"düz",20,-10,1000,1,0},{"30 derece yokuş",500,0,866,1,0},{"yan yatmış",0,1000,30,1,1},{"ters dönmüş",0,60,-1000,1,1},{"tekrar düz",0,0,1000,1,0},{"sensör koptu",0,0,1000,0,9},{"sensör geri geldi",0,0,1000,1,0}};
 int top=0,kotu=0;
 for(int t=0;t<7;t++){eg(T[t].x,T[t].y,T[t].z);var=T[t].var;uint64_t b=A->cycle,e=b+24000000,d=b+800000;int k=0;
  while(A->cycle<e){if(A->cycle>=d&&A->cycle<e-2400000){avr_raise_irq(pd,k&1);k++;if(!(k&1))top+=0;else top++;d+=8000;}int st=avr_run(A);if(st==cpu_Done||st==cpu_Crashed){puts("ÇÖKTÜ");return 1;}}
  int ok=son[5]==T[t].bek;kotu+=!ok;printf("%-22s durum %d (beklenen %d) x %5d y %5d z %5d darbe %5d  %s\n",T[t].ad,son[5],T[t].bek,son[2],son[3],son[4],son[1],ok?"DOĞRU":"YANLIŞ");}
 printf("satır %d, bozuk satır %d, verilen darbe %d, sayılan %d\n",satir,hata,top,son[1]);return kotu||hata||abs(top-son[1])>1;}
