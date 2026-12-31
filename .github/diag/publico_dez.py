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
z('conv', "SELECT c.em, c.anfitriao h, c.socio_anfitriao s, c.via_nat, (SELECT group_concat(d.produto || ':' || d.pago_em) FROM pedidos d WHERE d.aparelho = c.aparelho AND d.status = 'pago') p, (SELECT ate FROM planos x WHERE x.aparelho = c.anfitriao) hate, (SELECT MIN(pago_em) FROM pedidos d WHERE d.aparelho = c.anfitriao AND d.status = 'pago') hp, (SELECT menor FROM jogadores_nome n WHERE n.aparelho = c.aparelho) menor, (SELECT 1 FROM cortesias z WHERE z.aparelho = c.anfitriao) cort FROM (SELECT *, 0 AS via_nat FROM convites) c")
z('nat', 'SELECT via, COUNT(*) n, COUNT(DISTINCT padrinho) pad FROM natal_presente GROUP BY via')
z('natc', 'SELECT tipo, COUNT(*) n FROM natal_convite GROUP BY tipo')
z('natp', "SELECT c.tipo, COUNT(*) n FROM natal_presente p JOIN natal_convite c ON c.aparelho = p.padrinho WHERE p.via = 'convite' GROUP BY c.tipo")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
