kurt_io.hex: kurt_io.c
	avr-gcc -mmcu=atmega328p -Os -Wall -Wextra -o kurt_io.elf kurt_io.c
	avr-objcopy -O ihex -R .eeprom kurt_io.elf kurt_io.hex
	avr-size kurt_io.elf
deneme: kurt_io.hex deneme.c
	cc -O2 -o deneme deneme.c -lsimavr -lelf -lm
	./deneme kurt_io.elf
# İlk yükleme: iç osilatör 8 MHz, gerilim düşünce dur (2,7 V)
yukle: kurt_io.hex
	avrdude -c usbasp -p m328p -U lfuse:w:0xE2:m -U hfuse:w:0xD9:m -U efuse:w:0xFD:m -U flash:w:kurt_io.hex:i
