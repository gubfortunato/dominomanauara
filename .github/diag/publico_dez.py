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
# 23/12 (dono: "Quanto ao NPS, o que precisamos tratar?"). Só SELECT; sem apelido nem aparelho
D = "date((criado - 14400000) / 1000, 'unixepoch')"
z('geral', f"SELECT CASE WHEN criado < 1797393600000 - 604800000 THEN 'a: ate 08/12' WHEN criado < 1797393600000 THEN 'b: 09-15' ELSE 'c: 16-23' END AS periodo, socio, COUNT(*) AS n, SUM(nota>=9) AS prom, SUM(nota BETWEEN 7 AND 8) AS neu, SUM(nota<=6) AS det, SUM(completo) AS completos FROM nps GROUP BY periodo, socio")
z('gatilho', "SELECT gatilho, socio, COUNT(*) AS n, SUM(nota>=9) AS prom, SUM(nota<=6) AS det FROM nps GROUP BY gatilho, socio")
z('visto', "SELECT gatilho, SUM(n) AS n FROM nps_visto GROUP BY gatilho")
z('status', "SELECT status, COUNT(*) AS n, SUM(aparelho IS NOT NULL) AS topou, SUM(respondido IS NOT NULL) AS respondido, SUM(aparelho IS NOT NULL AND respondido IS NULL) AS topou_sem_resposta FROM nps GROUP BY status")
for k in range(3): z(f'q{k}', f"SELECT {D} AS dia, nota, socio, versao, gatilho, json_remove(q, '$.p10nome') AS q, status, obs, aparelho IS NOT NULL AS topou, respondido IS NOT NULL AS respondido FROM nps WHERE q IS NOT NULL AND rowid % 3 = {k} ORDER BY criado")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
