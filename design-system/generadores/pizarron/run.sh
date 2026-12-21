set -e
cd /home/user/sup/gen
rm -f ../project/*.dc.html
python3 pizarron.py | tail -1
python3 tableros.py | tail -1
python3 correcciones.py
