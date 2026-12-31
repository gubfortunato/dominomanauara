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

import hashlib, unicodedata, re
def nn(s): return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFD', str(s or '').lower()))
def hh(s): return hashlib.sha256(('dmz-ct|' + s).encode()).hexdigest()[:12]
D = lambda c: f"datetime(({c}-14400000)/1000,'unixepoch')"

DIA = 86400000
dm = lambda ms: time.strftime('%Y-%m-%d', time.gmtime((ms - 14400000) / 1000))
hoje = dm(A)
pr = q(f"SELECT p.aparelho, MIN(p.pago_em) AS d FROM pedidos p JOIN planos pl ON pl.aparelho = p.aparelho AND pl.ate > {A} WHERE p.status = 'pago' AND p.produto NOT IN ('aps','apq') GROUP BY p.aparelho HAVING MIN(p.pago_em) >= {A - 10*DIA}")
ve = comp = imp = av = parado = 0; por = {}
com = {r['aparelho'] for r in q("SELECT DISTINCT aparelho FROM avisos_id")}
jg = {}
for r in q(f"SELECT aparelho, dia FROM partidas_dia WHERE n > 0 AND dia >= '{dm(A - 11*DIA)}'"): jg.setdefault(r['aparelho'], set()).add(r['dia'])
from datetime import date
for r in pr:
    de = dm(r['d']); ate = dm(r['d'] + 9*DIA)
    if hoje > ate: continue
    d = {x for x in jg.get(r['aparelho'], set()) if de <= x <= ate}; n = len(d); rest = (date.fromisoformat(ate) - date.fromisoformat(hoje)).days + (0 if hoje in d else 1)
    if n >= 6: comp += 1
    elif n + rest < 6: imp += 1
    else:
        ve += 1; por[n] = por.get(n, 0) + 1; ult = max(d | {de})
        if ult <= dm(A - 3*DIA): parado += 1; av += r['aparelho'] in com
add('janela', [dict(na_janela=ve + comp + imp, veem_cartao=ve, completaram=comp, sem_tempo=imp, por_dias=por, parados_2_dias=parado, parados_com_aviso=av)])
add('avisos', q("SELECT COUNT(*) AS n, COUNT(DISTINCT aviso) AS aparelhos, datetime((MIN(em)-14400000)/1000,'unixepoch') AS de, datetime((MAX(em)-14400000)/1000,'unixepoch') AS ate FROM avisos_ev WHERE chave LIKE 'cm6:%'"))
add('mais_de_um_hoje', q(f"SELECT COUNT(*) AS n FROM (SELECT e.aviso FROM avisos_ev e WHERE e.em >= {A - 12*3600000} AND e.aviso IN (SELECT aviso FROM avisos_ev WHERE chave LIKE 'cm6:%') GROUP BY e.aviso HAVING COUNT(*) > 1)"))
add('falhas', q("SELECT hora, rota, n, erro FROM falhas ORDER BY hora DESC LIMIT 4"))
add('teste', q("SELECT COUNT(*) AS n FROM dono_aparelhos WHERE em > 4000000000000"))
# quantas pessoas pagaram em aparelhos diferentes em ate 5 dias, desde 01/12
pp = {}
for r in q("SELECT g.pessoa, d.aparelho, d.pago_em FROM pedidos d JOIN pagadores g ON g.pedido = d.id WHERE d.status = 'pago' AND g.pessoa IS NOT NULL AND d.pago_em >= 1796097600000 ORDER BY d.pago_em"): pp.setdefault(r['pessoa'], []).append(r)
rep = [k for k, v in pp.items() if any(b['aparelho'] != a['aparelho'] and b['pago_em'] - a['pago_em'] <= 5*DIA for a, b in zip(v, v[1:]))]
add('pagou_de_novo_em_5_dias_outro_aparelho', [dict(pessoas=len(pp), repetiram=len(rep))])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
