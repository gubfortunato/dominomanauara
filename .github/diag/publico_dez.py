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
FJ=FORA.replace('aparelho','j.aparelho',1)
DN=M%'j.primeiro'
NOV=f"SELECT j.aparelho AS a, j.primeiro AS p, {DN} AS d, j.jogou AS jg FROM jogadores j WHERE j.semente=0 AND {FJ} AND j.primeiro >= strftime('%s','2026-11-03 04:00:00')*1000"
SEM="strftime('%Y-%m-%d', d, 'weekday 0', '-6 days')"
add('novos por dia', q(f"SELECT d, COUNT(*) AS n, SUM(jg) AS jogou, SUM(EXISTS(SELECT 1 FROM partidas_dia x WHERE x.aparelho=a AND x.n>0)) AS partida, SUM(EXISTS(SELECT 1 FROM convites c WHERE c.aparelho=a)) AS conv, SUM(EXISTS(SELECT 1 FROM jogadores_nome n JOIN jogadores_nome o ON lower(trim(o.nome))=lower(trim(n.nome)) AND o.aparelho<>n.aparelho JOIN jogadores k ON k.aparelho=o.aparelho AND k.primeiro<p WHERE n.aparelho=a AND length(trim(n.nome))>2)) AS mesmonome FROM ({NOV}) GROUP BY d ORDER BY d"))
add('novos por hora', q(f"SELECT CASE WHEN d BETWEEN '2026-12-01' AND '2026-12-07' THEN 'A' ELSE 'B' END AS per, CAST(strftime('%H',(p-14400000)/1000,'unixepoch') AS INTEGER) AS h, COUNT(*) AS n FROM ({NOV}) WHERE d BETWEEN '2026-12-01' AND '2026-12-07' OR d BETWEEN '2026-12-15' AND '2026-12-21' GROUP BY per, h"))
add('funil por semana', q(f"SELECT {SEM} AS sem, COUNT(*) AS n, SUM(jg) AS mao, SUM(EXISTS(SELECT 1 FROM partidas_dia x WHERE x.aparelho=a AND x.n>0)) AS partida, SUM(EXISTS(SELECT 1 FROM acessos_hora h WHERE h.aparelho=a AND h.dia>d AND h.dia<=date(d,'+3 days'))) AS volta3, SUM(EXISTS(SELECT 1 FROM acessos_hora h WHERE h.aparelho=a AND h.dia>=date(d,'+7 days') AND h.dia<=date(d,'+13 days'))) AS sem2, SUM(EXISTS(SELECT 1 FROM pedidos o WHERE o.aparelho=a AND o.criado_em<p+604800000)) AS pedido, SUM(EXISTS(SELECT 1 FROM pedidos o WHERE o.aparelho=a AND o.status='pago' AND o.pago_em<p+604800000)) AS socio, SUM(EXISTS(SELECT 1 FROM convites c WHERE c.aparelho=a)) AS conv FROM ({NOV}) GROUP BY sem ORDER BY sem"))
add('ativos por dia', q(f"SELECT h.dia AS dia, COUNT(DISTINCT h.aparelho) AS n, COUNT(DISTINCT CASE WHEN {DN}=h.dia THEN h.aparelho END) AS novos, COUNT(DISTINCT CASE WHEN {DN}<h.dia AND {DN}>=date(h.dia,'-7 days') THEN h.aparelho END) AS sem1, COUNT(DISTINCT CASE WHEN {DN}<date(h.dia,'-7 days') AND {DN}>=date(h.dia,'-30 days') THEN h.aparelho END) AS mes1, COUNT(DISTINCT CASE WHEN {DN}<date(h.dia,'-30 days') THEN h.aparelho END) AS velho FROM acessos_hora h JOIN jogadores j ON j.aparelho=h.aparelho WHERE h.dia>='2026-11-10' AND {FJ} GROUP BY h.dia ORDER BY h.dia"))
add('convites por semana', q("SELECT strftime('%Y-%m-%d',(em-14400000)/1000,'unixepoch','weekday 0','-6 days') AS sem, COUNT(*) AS n, COUNT(DISTINCT anfitriao) AS anf, SUM(socio_anfitriao) AS so FROM convites GROUP BY sem ORDER BY sem"))
add('anfitrioes', q("SELECT k, COUNT(*) AS n FROM (SELECT CASE WHEN COUNT(*)>=10 THEN '10+' WHEN COUNT(*)>=5 THEN '5-9' WHEN COUNT(*)>=2 THEN '2-4' ELSE '1' END AS k FROM convites GROUP BY anfitriao) GROUP BY k"))
add('funil_uso', q("SELECT passo, modo, SUM(CASE WHEN dia BETWEEN '2026-12-08' AND '2026-12-14' THEN n ELSE 0 END) AS s1, SUM(CASE WHEN dia BETWEEN '2026-12-15' AND '2026-12-21' THEN n ELSE 0 END) AS s2 FROM funil_uso GROUP BY passo, modo LIMIT 40"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
