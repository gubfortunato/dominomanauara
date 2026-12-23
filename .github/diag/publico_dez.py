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
import os
K = os.environ.get('ASAAS_API_KEY', '')
def asaas(c):
    try:
        r = urllib.request.urlopen(urllib.request.Request('https://api.asaas.com/v3' + c, headers={'access_token': K, 'User-Agent': 'dominomanauara-servidor'}), timeout=25); return json.loads(r.read().decode())
    except urllib.error.HTTPError as e: return {'erro': e.code}
    except Exception as e: return {'erro': type(e).__name__}
S1 = q("SELECT s.assinatura, s.aparelho, s.produto, s.valor, s.pagos, date((s.criado_em-14400000)/1000,'unixepoch') AS criada, datetime((p.ate-14400000)/1000,'unixepoch') AS plano_ate, n.numero, (SELECT nome FROM jogadores_nome j WHERE j.aparelho=s.aparelho) AS nome, (SELECT datetime((pr.visto_em-14400000)/1000,'unixepoch') FROM presenca pr WHERE pr.aparelho=s.aparelho) AS visto, (SELECT COUNT(*) FROM pedidos x WHERE x.aparelho=s.aparelho AND x.status='pago') AS pedidos_pagos FROM assinaturas s LEFT JOIN planos p ON p.aparelho=s.aparelho LEFT JOIN socio_numeros n ON n.codigo=p.codigo WHERE s.status='ativa' AND s.assinatura IS NOT NULL ORDER BY p.ate")
R = []
for x in S1:
    if 'erro' in x: R.append(x); continue
    a = asaas('/subscriptions/' + x['assinatura']); y = asaas('/subscriptions/' + x['assinatura'] + '/payments?limit=20')
    pg = sorted([(z.get('dueDate'), z.get('status'), z.get('value'), z.get('confirmedDate') or z.get('paymentDate'), (z.get('creditCard') or {}).get('creditCardBrand')) for z in y.get('data', [])])
    c = {k: v for k, v in x.items() if k not in ('assinatura', 'aparelho')}
    if (x.get('plano_ate') or '') >= '2027-01-01': c.pop('nome', None); c.pop('visto', None)
    c['asaas'] = a.get('status', a.get('erro')); c['cob'] = pg; R.append(c)
add('assinaturas no cartao, direto do Asaas', R)
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
