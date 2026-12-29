set -e
cd /home/claude/work
python3 tools_elm/psp/ui_relabel2.py ANIME_acc.bin ui2.tsv ANIME_ui_t.bin >/dev/null
python3 title_logo.py ANIME_ui_t.bin ANIME_t3.bin >/dev/null
python3 tools_elm/psp/ui_relabel3.py ANIME_t3.bin ui3.tsv ANIME_t4.bin >/dev/null
python3 tools_elm/psp/ui_relabel3.py ANIME_t4.bin ui4.tsv ANIME_t5.bin >/dev/null
python3 tools_elm/psp/ui_relabel3.py ANIME_t5.bin ui5.tsv ANIME_t6.bin >/dev/null
python3 tools_elm/psp/ui_relabel3.py ANIME_t6.bin ui6.tsv ANIME_t7.bin >/dev/null
python3 tools_elm/psp/ui_relabel3.py ANIME_t7.bin ui7.tsv ANIME_t8.bin >/dev/null
python3 tools_elm/psp/ui_relabel3.py ANIME_t8.bin ui8.tsv ANIME_t9.bin >/dev/null
python3 tx_relabel.py ANIME_t9.bin 427480 ui9.tsv ANIME_t10.bin
python3 tx_relabel.py ANIME_t10.bin 6d2480 ui10.tsv ANIME_t11.bin grey
FW= python3 tx_relabel.py ANIME_t11.bin 6f2c80 ui11.tsv ANIME_t12.bin
echo built
