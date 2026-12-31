# 29/12 (dono: "avaliação do crescimento de acordo com os dados do adm; revise se tudo está correto"). Só SELECT e GET; códigos viram resumo. Sai criptografado.
import json, subprocess, sys, time, os, re, hashlib, urllib.request, urllib.error, datetime
OUT = sys.argv[1]; D = os.environ['GITHUB_WORKSPACE'] + '/.github/diag'
wt = open('wrangler.toml').read(); idb = re.search(r'database_id\s*=\s*"([0-9a-f-]{30,})"', wt).group(1)
r = subprocess.run(['node', D + '/adm_novo.mjs', '/tmp/adm.txt', D + '/srvnovo'], env=dict(os.environ, D1_ID=idb), capture_output=True, text=True, timeout=800)
L = []
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
add('adm', [open('/tmp/adm.txt').read() if os.path.exists('/tmp/adm.txt') else 'sem', r.stderr[-600:]])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
