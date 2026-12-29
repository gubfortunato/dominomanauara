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
z('abandonos por dia', 'SELECT dia, COUNT(*) aparelhos, SUM(n) total, SUM(n>=3) com3, MAX(n) maior FROM abandonos GROUP BY dia ORDER BY dia DESC LIMIT 6')
z('ele na fila', "SELECT (SELECT SUM(n) FROM abandonos WHERE aparelho=(SELECT para FROM rede_bloq WHERE em=(SELECT criado_em FROM mensagens WHERE marca LIKE 'rede:%' ORDER BY id DESC LIMIT 1) LIMIT 1)) dele, (SELECT COUNT(*) FROM (SELECT aparelho, SUM(n) t FROM abandonos GROUP BY aparelho) WHERE t > (SELECT SUM(n) FROM abandonos WHERE aparelho=(SELECT para FROM rede_bloq WHERE em=(SELECT criado_em FROM mensagens WHERE marca LIKE 'rede:%' ORDER BY id DESC LIMIT 1) LIMIT 1))) acima, (SELECT COUNT(DISTINCT aparelho) FROM abandonos) total")
z('partidas dele por dia', "SELECT dia, n FROM partidas_dia WHERE aparelho=(SELECT para FROM rede_bloq WHERE em=(SELECT criado_em FROM mensagens WHERE marca LIKE 'rede:%' ORDER BY id DESC LIMIT 1) LIMIT 1) ORDER BY dia DESC LIMIT 8")
z('presente', "SELECT via, datetime(ate/1000-14400,'unixepoch') ate FROM natal_presente WHERE aparelho=(SELECT para FROM rede_bloq WHERE em=(SELECT criado_em FROM mensagens WHERE marca LIKE 'rede:%' ORDER BY id DESC LIMIT 1) LIMIT 1)")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
