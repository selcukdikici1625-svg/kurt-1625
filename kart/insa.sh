#!/bin/sh
# Şema -> kart -> otomatik yol -> denetim. FR = freerouting.jar yolu
set -e
mkdir -p /tmp/k; python3 uret.py; python3 yol.py dsn
xvfb-run -a java -jar "${FR:-/tmp/fr.jar}" -de /tmp/k/k.dsn -do /tmp/k/k.ses -mp 60 >/tmp/k/fr.log 2>&1
python3 yol.py ses
B=kurt_io.kicad_pcb;mkdir -p uretim/gerber gorsel
kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.SilkS,B.SilkS,Edge.Cuts -o uretim/gerber/ $B
kicad-cli pcb export drill -o uretim/gerber/ $B
kicad-cli pcb export pos --format csv --units mm -o uretim/dizgi_konum.csv $B
kicad-cli pcb export step --subst-models -f -o uretim/kurt_io.step $B
kicad-cli sch export pdf -o uretim/sema.pdf kurt_io.kicad_sch
kicad-cli sch export svg -e -o gorsel kurt_io.kicad_sch
kicad-cli pcb export pdf -l F.Cu,Edge.Cuts,F.SilkS -o uretim/bakir_ust.pdf $B
kicad-cli pcb export pdf -l B.Cu,Edge.Cuts,B.SilkS -o uretim/bakir_alt.pdf $B
cp /tmp/k/drc.rpt uretim/denetim_raporu.txt
(cd uretim/gerber && rm -f ../KURT-IO_gerber.zip && zip -q ../KURT-IO_gerber.zip *)
