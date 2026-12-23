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
D7="date('now','-4 hours','-6 days')"
SOC=f"(SELECT p.ate>{A} FROM planos p WHERE p.aparelho=r.aparelho)"
add('ritmo 7 dias', q(f"SELECT COUNT(DISTINCT aparelho) AS ap, SUM(jogadas) AS jog, SUM(rapidas) AS rap, SUM(soma_ms) AS soma, SUM(sem_app) AS sem FROM ritmo r WHERE dia>={D7} AND {FORA}"))
add('por aparelho: mais rapidos e sem app', q(f"SELECT substr(aparelho,1,3) AS a, SUM(jogadas) AS j, SUM(rapidas) AS rap, ROUND(100.0*SUM(rapidas)/MAX(1,SUM(jogadas))) AS pct, SUM(soma_ms)/MAX(1,SUM(jogadas)) AS media, SUM(sem_app) AS sem, {SOC} AS socio, (r.aparelho IN (SELECT aparelho FROM dono_aparelhos)) AS dono, (r.aparelho IN (SELECT aparelho FROM bloqueios)) AS bloq, (SELECT COUNT(DISTINCT a.dia||a.hora) FROM acessos_hora a WHERE a.aparelho=r.aparelho AND a.dia>={D7}) AS horas FROM ritmo r WHERE dia>={D7} GROUP BY aparelho HAVING sem>0 OR (j>=30 AND (pct>=30 OR media<1800)) ORDER BY sem DESC, pct DESC LIMIT 60"))
add('distribuicao pct rapidas (30+ jogadas)', q(f"SELECT CASE WHEN pct<5 THEN '0-4' WHEN pct<10 THEN '5-9' WHEN pct<20 THEN '10-19' WHEN pct<30 THEN '20-29' WHEN pct<40 THEN '30-39' WHEN pct<50 THEN '40-49' ELSE '50+' END AS f, COUNT(*) AS n FROM (SELECT 100.0*SUM(rapidas)/SUM(jogadas) AS pct FROM ritmo r WHERE dia>={D7} AND {FORA} GROUP BY aparelho HAVING SUM(jogadas)>=30) GROUP BY f"))
add('bloqueios por motivo', q("SELECT motivo, COUNT(*) AS n FROM bloqueios GROUP BY motivo ORDER BY n DESC LIMIT 20"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
