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

z('mensagens total', "SELECT COUNT(*) n FROM mensagens")
z('mensagens dificuldade', """SELECT date(criado_em/1000-14400,'unixepoch') d, tipo, substr(texto,1,260) t FROM mensagens WHERE (lower(texto) LIKE '%robo%' OR lower(texto) LIKE '%robô%' OR texto LIKE '%turma do bairro%' OR texto LIKE '%maquina%' OR texto LIKE '%máquina%' OR lower(texto) LIKE '%dificil%' OR lower(texto) LIKE '%difícil%' OR lower(texto) LIKE '%impossivel%' OR lower(texto) LIKE '%impossível%' OR lower(texto) LIKE '%só perco%' OR lower(texto) LIKE '%nunca ganho%') ORDER BY criado_em DESC LIMIT 60""")
z('nps dificuldade', """SELECT date(criado/1000-14400,'unixepoch') d, nota, socio, substr(q,1,420) t FROM nps WHERE (lower(q) LIKE '%robo%' OR lower(q) LIKE '%robô%' OR q LIKE '%turma do bairro%' OR q LIKE '%maquina%' OR q LIKE '%máquina%' OR lower(q) LIKE '%dificil%' OR lower(q) LIKE '%difícil%' OR lower(q) LIKE '%impossivel%' OR lower(q) LIKE '%impossível%' OR lower(q) LIKE '%só perco%' OR lower(q) LIKE '%nunca ganho%') ORDER BY criado DESC LIMIT 60""")
z('vitorias por faixa', """WITH h AS (SELECT json_extract(json_extract(dados,'$."dmz-historico"'),'$.partidas') p, json_extract(json_extract(dados,'$."dmz-historico"'),'$.partidasVencidas') v FROM progresso WHERE json_valid(dados)) SELECT CASE WHEN p<5 THEN 'a 1-4' WHEN p<10 THEN 'b 5-9' WHEN p<30 THEN 'c 10-29' WHEN p<100 THEN 'd 30-99' WHEN p<300 THEN 'e 100-299' ELSE 'f 300+' END faixa, COUNT(*) aparelhos, ROUND(100.0*SUM(v)/SUM(p),1) pct, SUM(100.0*v/p<30) abaixo30, SUM(100.0*v/p<20) abaixo20 FROM h WHERE p>0 GROUP BY 1 ORDER BY 1""")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
