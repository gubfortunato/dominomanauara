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
FJ=FORA.replace('aparelho','j.aparelho',1)
for k in range(4): z(f'jog{k}', f"SELECT group_concat(j.rowid||','||(j.primeiro/60000)||','||j.jogou||','||j.partidas||','||j.semente,';') AS x FROM jogadores j WHERE j.rowid%4={k} AND {FJ}")
for a,b in (('2026-11-03','2026-11-14'),('2026-11-15','2026-11-24'),('2026-11-25','2026-12-02'),('2026-12-03','2026-12-10'),('2026-12-11','2026-12-17'),('2026-12-18','2026-12-23')):
    z(f'ac{a}', f"SELECT dia, group_concat(r) AS x FROM (SELECT DISTINCT h.dia AS dia, j.rowid AS r FROM acessos_hora h JOIN jogadores j ON j.aparelho=h.aparelho WHERE h.dia BETWEEN '{a}' AND '{b}') GROUP BY dia")
z('conv', "SELECT c.em/60000 AS em, j.rowid AS r, (SELECT rowid FROM jogadores k WHERE k.aparelho=c.anfitriao) AS an, c.socio_anfitriao AS so FROM convites c JOIN jogadores j ON j.aparelho=c.aparelho")
z('ped', "SELECT j.rowid AS r, MIN(p.criado_em)/60000 AS c, MIN(CASE WHEN p.status='pago' THEN p.pago_em END)/60000 AS g FROM pedidos p JOIN jogadores j ON j.aparelho=p.aparelho GROUP BY j.rowid")
z('part', "SELECT dia, COUNT(*) AS n, SUM(n) AS p FROM partidas_dia GROUP BY dia ORDER BY dia")
z('funil_uso', "SELECT dia, passo, modo, n FROM funil_uso WHERE dia>='2026-12-01'")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
