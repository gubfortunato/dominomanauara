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
H="json_extract(dados,'$.\"dmz-historico\"')"
def c(k): return f"COALESCE(json_extract({H},'$.{k}'),0)"
add('hist', q(f"SELECT {c('partidas')} AS p, {c('partidasVencidas')} AS v, {c('jogos')} AS j, {c('vitorias')} AS w, {c('maos')} AS m, {c('batidas')} AS b, {c('galos')} AS g, {c('missoesDias')} AS mi, COALESCE(json_array_length({H},'$.sextas'),0) AS sx, (json_extract(dados,'$.\"dmz-copa357\"') IS NOT NULL) AS cp, json_extract(json_extract(dados,'$.\"dmz-nivel\"'),'$.xp') AS xp, (SELECT pl.ate>{A} FROM planos pl WHERE pl.aparelho=r.aparelho) AS so, substr(aparelho,1,4) AS a, (SELECT COALESCE(SUM(jogadas),0) FROM ranking k WHERE k.aparelho=r.aparelho AND k.periodo LIKE 'M%') AS rj, (SELECT COALESCE(SUM(ganhas),0) FROM ranking k WHERE k.aparelho=r.aparelho AND k.periodo LIKE 'M%') AS rg, json_extract(dados,'$.\"dmz-estante\"') AS raras FROM progresso r WHERE {FORA} LIMIT 900"))
add('colunas ranking', q("SELECT sql FROM sqlite_master WHERE name LIKE 'ranking%'"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
