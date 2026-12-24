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
# 23/12: medalhas da calcada: quantos aparelhos ja cumpriram cada meta. So contas. So SELECT
B = f"""(SELECT CAST(json_extract(h,'$.partidas') AS INTEGER) AS p, CAST(json_extract(h,'$.partidasVencidas') AS INTEGER) AS v, CAST(json_extract(h,'$.batidas') AS INTEGER) AS b, CAST(json_extract(h,'$.galos') AS INTEGER) AS g, CAST(json_extract(h,'$.maos') AS INTEGER) AS m, CAST(json_extract(h,'$.vitorias') AS INTEGER) AS j, COALESCE(CAST(json_extract(h,'$.missoesDias') AS INTEGER),0) AS d
 FROM (SELECT json_extract(dados,'$."dmz-historico"') AS h FROM progresso WHERE {FORA}) WHERE h IS NOT NULL AND json_valid(h))"""
def f(c, l): return ', '.join(f"SUM({c} >= {x}) AS m{x}" for x in l)
z('base', f"SELECT COUNT(*) AS n, SUM(p>=1) AS jogou, SUM(p>=25) AS p25 FROM {B}")
z('vencidas', f"SELECT {f('v',[5,10,25,50,100,150,200,250,300,400,500])} FROM {B}")
z('jogos', f"SELECT {f('j',[1,3,5,10,15,20,30,50,75,100])} FROM {B}")
z('batidas', f"SELECT {f('b',[10,25,50,100,150,200,250,500])} FROM {B}")
z('partidas', f"SELECT {f('p',[25,50,100,200,300,500,750])} FROM {B}")
z('galos', f"SELECT {f('g',[1,3,5,10,15,20,25,40,50,75,100])} FROM {B}")
z('maos', f"SELECT {f('m',[100,300,500,1000,1500,2000,3000])} FROM {B}")
z('chaves do historico e das missoes', "SELECT (SELECT GROUP_CONCAT(DISTINCT key) FROM progresso, json_each(json_extract(dados,'$.\"dmz-historico\"'))) AS h, (SELECT GROUP_CONCAT(DISTINCT key) FROM progresso, json_each(json_extract(dados,'$.\"dmz-missoes\"'))) AS m")
z('dias de missao', f"SELECT {f('d',[1,3,7,15,20,30,45,60])} FROM {B}")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
