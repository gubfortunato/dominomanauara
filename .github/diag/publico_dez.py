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
# 23/12: trofeus da estante: quantos aparelhos ja passaram de cada marca. So contas, sem aparelho nem nome. So SELECT
B = f"""(SELECT CAST(json_extract(h,'$.partidas') AS INTEGER) AS p, CAST(json_extract(h,'$.partidasVencidas') AS INTEGER) AS v, CAST(json_extract(h,'$.batidas') AS INTEGER) AS b, CAST(json_extract(h,'$.galos') AS INTEGER) AS g, CAST(json_extract(h,'$.maos') AS INTEGER) AS m
 FROM (SELECT json_extract(dados,'$."dmz-historico"') AS h FROM progresso WHERE {FORA}) WHERE h IS NOT NULL AND json_valid(h))"""
def faixas(c, l): return ', '.join(f"SUM({c} >= {x}) AS m{x}" for x in l)
z('base', f"SELECT COUNT(*) AS com_historico, SUM(p >= 1) AS jogou, SUM(p >= 10) AS p10, SUM(p >= 50) AS p50, SUM(p) AS sp, SUM(v) AS sv, SUM(b) AS sb, SUM(g) AS sg, SUM(m) AS sm FROM {B}")
z('partidas', f"SELECT {faixas('p',[100,250,500,1000,1500,2000,2500,3000,5000])}, MAX(p) AS maior FROM {B}")
z('ganhas', f"SELECT {faixas('v',[100,250,500,750,1000,1500,2000,2500,3000])}, MAX(v) AS maior FROM {B}")
z('batidas', f"SELECT {faixas('b',[100,250,500,1000,1500,2000,2500,3000,5000,7500])}, MAX(b) AS maior FROM {B}")
z('galos', f"SELECT {faixas('g',[1,5,10,25,50,75,100,150,200,300])}, MAX(g) AS maior FROM {B}")
z('raras pelo cartao', """SELECT COUNT(*) AS cartoes, SUM(substr(e,5,1)='1') AS sena, SUM(substr(e,6,1)='1') AS lavada, SUM(substr(e,7,1)='1') AS virada, SUM(substr(e,8,1)='1') AS invicto, SUM(substr(e,9,1)='1') AS quatro, SUM(substr(e,5,5)='11111') AS todas, SUM(substr(e,5,5)='00000') AS nenhuma FROM (SELECT json_extract(cartao,'$.est') AS e FROM rede_gente WHERE cartao IS NOT NULL AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)) WHERE e IS NOT NULL""")
z('raras por quantas partidas a pessoa jogou', """SELECT CASE WHEN n >= 1000 THEN 'd 1000+' WHEN n >= 300 THEN 'c 300 a 999' WHEN n >= 100 THEN 'b 100 a 299' ELSE 'a menos de 100' END AS jogou, COUNT(*) AS gente, SUM(substr(e,5,1)='1') AS sena, SUM(substr(e,6,1)='1') AS lavada, SUM(substr(e,7,1)='1') AS virada, SUM(substr(e,8,1)='1') AS invicto, SUM(substr(e,9,1)='1') AS quatro
 FROM (SELECT json_extract(r.cartao,'$.est') AS e, CAST(json_extract(json_extract(p.dados,'$."dmz-historico"'),'$.partidas') AS INTEGER) AS n FROM rede_gente r JOIN progresso p ON p.aparelho = r.aparelho WHERE r.cartao IS NOT NULL AND r.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)) WHERE e IS NOT NULL GROUP BY 1 ORDER BY 1""")
z('conquistas feitas (cartao)', """SELECT COUNT(*) AS n, SUM(f >= 5) AS c5, SUM(f >= 10) AS c10, SUM(f >= 15) AS c15, SUM(f >= 20) AS c20, SUM(f >= 25) AS c25, MAX(f) AS maior FROM (SELECT CAST(substr(json_extract(cartao,'$.est'), instr(json_extract(cartao,'$.est'),'.')+1) AS INTEGER) AS f FROM rede_gente WHERE cartao IS NOT NULL AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) AND json_extract(cartao,'$.est') LIKE '%.%')""")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
