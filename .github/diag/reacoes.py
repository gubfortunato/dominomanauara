# 09/12 (ranking das reações pedido pelo dono em 02/12): só SELECT; só contagens por dia e por frase (sem quem mandou). Sai criptografado.
import json, subprocess, sys
OUT = sys.argv[1]
r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', 'SELECT dia, k, n FROM reacao_uso ORDER BY dia, k'], capture_output=True, text=True)
try: rows = json.loads(r.stdout)[0]['results']
except Exception: rows = [{'erro': (r.stderr or r.stdout or '')[-300:]}]
open(OUT, 'a').write('== reacao_uso\n' + json.dumps(rows) + '\n')
