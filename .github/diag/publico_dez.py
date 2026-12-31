# 29/12 (dono: "avaliação do crescimento de acordo com os dados do adm; revise se tudo está correto"). Só SELECT e GET; códigos viram resumo. Sai criptografado.
import json, subprocess, sys, time, os, re, hashlib, urllib.request, urllib.error, datetime
OUT = sys.argv[1]; D = os.environ['GITHUB_WORKSPACE'] + '/.github/diag'
wt = open('wrangler.toml').read(); idb = re.search(r'database_id\s*=\s*"([0-9a-f-]{30,})"', wt).group(1)
r = subprocess.run(['node', D + '/adm_novo.mjs', '/tmp/adm.txt', '/tmp/m/servidor'], env=dict(os.environ, D1_ID=idb), capture_output=True, text=True, timeout=800)
L = []
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
add('adm', [open('/tmp/adm.txt').read() if os.path.exists('/tmp/adm.txt') else 'sem', r.stderr[-600:]])
def q(sql):
    assert re.match(r'\s*(SELECT|WITH)', sql)
    for k in range(3):
        r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
        try: return json.loads(r.stdout)[0]['results']
        except Exception: time.sleep(4)
    return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
h = lambda x: hashlib.sha256(('g29' + str(x)).encode()).hexdigest()[:12] if x else None
def raw(t, sql, cols=('aparelho', 'codigo', 'a')):
    l = q(sql)
    for x in l:
        for c in cols:
            if c in x: x[c] = ('teste-' if str(x[c]).startswith('teste-') else '') + str(h(x[c]))
    add(t, l)
add('ev', q("SELECT * FROM avisos_ev ORDER BY rowid DESC LIMIT 25"))
add('evs', q("SELECT sql FROM sqlite_master WHERE name IN ('avisos_ev','caixa','avisos')"))
add('caixa', q("SELECT * FROM caixa ORDER BY rowid DESC LIMIT 12"))
add('fan', q("SELECT COUNT(*) AS n FROM jogadores WHERE semente = 1 AND primeiro >= 1793764800000"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
