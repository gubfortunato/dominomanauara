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
COM = "strftime('%s','2026-12-21 21:46:00')*1000"
FIM = "strftime('%s','2027-01-01 04:00:00')*1000"
FP = FORA.replace('aparelho', 'p.aparelho', 1)
BASE = f"""WITH ult AS (SELECT aparelho, produto, valor, pago_em, ROW_NUMBER() OVER (PARTITION BY aparelho ORDER BY pago_em DESC) AS k FROM pedidos WHERE status='pago'),
 v AS (SELECT p.aparelho, p.ate, COALESCE(u.produto,'sem pagamento') AS produto, u.valor AS valor, (SELECT MAX(a.status='ativa') FROM assinaturas a WHERE a.aparelho=p.aparelho) AS ativa,
  (SELECT COUNT(*) FROM pedidos x WHERE x.aparelho=p.aparelho AND x.status='pago' AND x.produto IN ('ap1','apm')) AS mensais
  FROM planos p LEFT JOIN ult u ON u.aparelho=p.aparelho AND u.k=1 WHERE p.aparelho NOT LIKE 'teste-%' AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos))"""
from collections import defaultdict, Counter
import unicodedata, re
def ch(n):
    t = unicodedata.normalize('NFD', str(n or '')).lower(); return re.sub('[^a-z0-9]', '', ''.join(c for c in t if not unicodedata.combining(c)))
PL = {r['aparelho']: r for r in q("SELECT aparelho, ate, desde FROM planos")}
NM = {r['aparelho']: ch(r['nome']) for r in q("SELECT aparelho, nome FROM jogadores_nome")}
JG = {r['aparelho']: r for r in q("SELECT aparelho, primeiro, ultimo, partidas FROM jogadores")}
dono = {r['aparelho'] for r in q("SELECT aparelho FROM dono_aparelhos")}
soc = defaultdict(list)
for a, r in PL.items():
    if (r['ate'] or 0) > 1797000000000: soc[NM.get(a)].append(a)
g = lambda sql: {(r['aparelho'], r['dia']): r for r in q(sql)}
LI = g("SELECT * FROM limites WHERE dia>='2026-12-16'"); OF = g("SELECT * FROM offline_uso WHERE dia>='2026-12-16'"); IU = g("SELECT * FROM intervalo_uso WHERE dia>='2026-12-16'"); HH = g("SELECT * FROM hh_placar WHERE dia>='2026-12-16'"); QJ = q("SELECT * FROM quarta_jog LIMIT 1")
N = q("SELECT dia, aparelho, n FROM partidas_dia WHERE dia>='2026-12-16' AND n>=10")
c = Counter(); R = []; Q = defaultdict(set)
for r in N:
    a, d = r['aparelho'], r['dia']
    if a in dono or a.startswith('teste-'): continue
    p = PL.get(a)
    if p and (p['ate'] or 0) > 0 and time.strftime('%Y-%m-%d', time.gmtime((p['ate'] - 4*3600000)/1000)) >= d: c['socio neste aparelho'] += 1; Q['socio'].add(a); continue
    nome = NM.get(a); outro = [b for b in soc.get(nome, []) if b != a] if nome else []
    # trocou: o aparelho com o plano tem o mesmo apelido e um total de partidas parecido ou maior
    if outro and any(abs((JG.get(b) or {}).get('partidas', 0) - (JG.get(a) or {}).get('partidas', 0)) <= 200 or (JG.get(b) or {}).get('partidas', 0) >= (JG.get(a) or {}).get('partidas', 0) for b in outro): c['socio que trocou de aparelho'] += 1; Q['trocou'].add(a); continue
    li, of, iu, hh = LI.get((a, d), {}), OF.get((a, d), {}), IU.get((a, d), {}), HH.get((a, d), {})
    soma = (li.get('partidas') or 0) + (li.get('publicas') or 0) + (li.get('desafios') or 0) + (of.get('n') or 0) + (iu.get('n') or 0) + (hh.get('partidas') or 0)
    k = 'dentro do gratis' if r['n'] <= soma + 1 else 'sobra'
    c[k] += 1; Q[k].add(a)
    if k == 'sobra': R.append({'ap': a[:5], 'd': d[5:], 'w': time.strftime('%a', time.strptime(d, '%Y-%m-%d')), 'n': r['n'], 'pub': li.get('publicas'), 'ami': li.get('partidas'), 'off': of.get('n'), 'int': iu.get('n'), 'hh': hh.get('partidas'), 'era': bool(p), 'tot': (JG.get(a) or {}).get('partidas'), 'pri': time.strftime('%d/%m', time.gmtime((JG.get(a) or {}).get('primeiro', 0)/1000))})
add('aparelho-dia com 10 ou mais partidas, 16 a 23/12', [dict(c)]); add('aparelhos diferentes', [{k: len(v) for k, v in Q.items()}]); add('socios ativos', [{'n': len([1 for r in PL.values() if (r['ate'] or 0) > A])}])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
