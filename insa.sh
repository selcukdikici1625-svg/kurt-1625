C=/root/.cache/cad.sL7KnU; P=/home/claude/cad-8a9e/project
timeout 280 $C model.build $P "{\"picture\":\"/tmp/k/bak.png\"}" > /tmp/k/b.txt 2>&1; grep -E "ERROR|OVERLAP|overlap|TOTAL|fault|rror" /tmp/k/b.txt | cut -c1-${1:-1800}
