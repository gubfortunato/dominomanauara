# 22/12: conferir as reguas do painel da auditoria das 21h (pedido do dono). Só SELECT, só contas, sem nome de Turma. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
import urllib.request, urllib.error
def pega(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
    except Exception as e: return 0, repr(e)[:300]
M = "date((%s - 14400000) / 1000, 'unixepoch')"
P = M % 'pago_em'
FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
def z(t,sql): add(t, q(sql)); time.sleep(4)
z('lista', "SELECT e.chave, COUNT(*) n, COUNT(DISTINCT e.aviso) av, SUM(CASE WHEN a.id IS NULL THEN 1 ELSE 0 END) sairam FROM avisos_ev e LEFT JOIN avisos a ON a.id = e.aviso WHERE e.chave LIKE 'c26%' GROUP BY e.chave")
z('inscritos', 'SELECT COUNT(*) n FROM avisos')
z('semlista', "SELECT COUNT(*) n FROM avisos a WHERE NOT EXISTS (SELECT 1 FROM avisos_ev e WHERE e.aviso = a.id AND e.chave = 'c26:lista')")
z('tipo', "SELECT CASE WHEN a.endpoint LIKE '%apple%' THEN 'iphone' ELSE 'android' END s, COUNT(*) n FROM avisos_ev e JOIN avisos a ON a.id = e.aviso WHERE e.chave = 'c26:lista' GROUP BY s")
z('cx', "SELECT * FROM caixa WHERE chave LIKE 'c26%'")
z('fal', 'SELECT hora, rota, n, substr(erro,1,120) erro FROM falhas ORDER BY hora DESC LIMIT 12')
z('agora', "SELECT datetime('now','-4 hours') t")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
