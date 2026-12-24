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
# 23/12 21h30: mesas com amigos funcionando? So contas (GET publico e SELECT), sem nome nem numero de mesa
z('agora', "SELECT datetime('now','-4 hours') AS manaus")
st, tx = pega('https://api.gubfort.workers.dev/vivo/mesas')
try:
    j = json.loads(tx); ms = j.get('mesas') or j if isinstance(j, dict) else j
    ms = ms if isinstance(ms, list) else []
    r = {}
    for m in ms:
        k = 'rapida' if m.get('publica') else 'amigos'; h = sum(1 for c in (m.get('cad') or []) if c and not c.get('bot')); d = r.setdefault(k, {'mesas': 0, 'gente': 0, 'com_1': 0, 'com_2': 0, 'com_3_ou_4': 0, 'com_dupla': 0})
        d['mesas'] += 1; d['gente'] += h; d['com_1' if h <= 1 else 'com_2' if h == 2 else 'com_3_ou_4'] += 1
        g = [bool(c and not c.get('bot')) for c in (m.get('cad') or [])]
        if len(g) == 4 and ((g[0] and g[2]) or (g[1] and g[3])): d['com_dupla'] += 1
    add('mesas jogando agora', [{'tipo': k, **v} for k, v in r.items()] + [{'status': st, 'chaves': list(j.keys())[:8] if isinstance(j, dict) else 'lista'}])
except Exception as e: add('mesas jogando agora', [{'erro': repr(e)[:200], 'st': st}])
import os
K = os.environ.get('ASAAS_API_KEY', ''); AS = 'https://api-sandbox.asaas.com/v3' if '_hmlg_' in K else 'https://api.asaas.com/v3'
def aget(u):   # so GET
    try:
        r = urllib.request.urlopen(urllib.request.Request(AS + u, headers={'access_token': K, 'User-Agent': 'dominomanauara', 'accept': 'application/json'}), timeout=25); return json.loads(r.read().decode())
    except urllib.error.HTTPError as e: return {'erro': e.code}
    except Exception as e: return {'erro': repr(e)[:80]}
V = q("SELECT a.pedido, a.aparelho, a.assinatura, a.produto, a.valor, a.promo, a.pagos, a.status, datetime((a.criado_em-14400000)/1000,'unixepoch') AS assinou, u.alertas, datetime((u.em-14400000)/1000,'unixepoch') AS conferida, (SELECT nome FROM jogadores_nome j WHERE j.aparelho=a.aparelho) AS nome, (SELECT datetime((ate-14400000)/1000,'unixepoch') FROM planos p WHERE p.aparelho=a.aparelho) AS plano_ate, (SELECT ate > CAST(strftime('%s','now') AS INTEGER)*1000 FROM planos p WHERE p.aparelho=a.aparelho) AS valendo, (SELECT datetime((ultimo-14400000)/1000,'unixepoch') FROM jogadores j WHERE j.aparelho=a.aparelho) AS abriu_ultimo, (SELECT partidas FROM jogadores j WHERE j.aparelho=a.aparelho) AS partidas, (SELECT via FROM natal_presente n WHERE n.aparelho=a.aparelho) AS natal, (SELECT COUNT(*) FROM avisos_id i JOIN avisos v ON v.endpoint=i.endpoint WHERE i.aparelho=a.aparelho) AS tem_avisos, (SELECT GROUP_CONCAT(datetime((enviado_em-14400000)/1000,'unixepoch')) FROM lembretes_plano l WHERE l.aparelho=a.aparelho) AS avisos_enviados FROM assinaturas a JOIN assinaturas_auditoria u ON u.pedido=a.pedido WHERE u.alertas LIKE '%vencida%' AND a.aparelho NOT LIKE 'teste-%'")
out = []
for v in V:
    if 'erro' in v: out.append(v); continue
    ped = q("SELECT produto, valor, status, datetime((criado_em-14400000)/1000,'unixepoch') AS criado, datetime((pago_em-14400000)/1000,'unixepoch') AS pago FROM pedidos WHERE aparelho = '%s' ORDER BY criado_em" % v['aparelho'].replace("'", ''))
    pg = aget('/subscriptions/%s/payments?limit=30' % v['assinatura']); sub = aget('/subscriptions/%s' % v['assinatura'])
    cob = [{k: x.get(k) for k in ('status', 'value', 'originalDueDate', 'dueDate', 'paymentDate', 'confirmedDate', 'dateCreated', 'billingType')} for x in pg.get('data', [])] or pg
    v2 = {k: v[k] for k in v if k not in ('aparelho', 'pedido', 'assinatura')}
    out.append({'caso': v2, 'pedidos_jogo': [x for x in ped if x.get('status') in ('pago','devolvido')], 'pedidos_nao_pagos': sum(1 for x in ped if x.get('status') not in ('pago','devolvido')), 'asaas_cobrancas': cob, 'asaas_assinatura': {k: sub.get(k) for k in ('status', 'value', 'cycle', 'nextDueDate', 'deleted', 'erro')}})
add('vencidas', out)
z('todas as ativas', "SELECT a.status, COUNT(*) AS n, SUM(u.alertas LIKE '%vencida%') AS vencidas, SUM(u.alertas='[]') AS sem_alerta FROM assinaturas a LEFT JOIN assinaturas_auditoria u ON u.pedido=a.pedido WHERE a.aparelho NOT LIKE 'teste-%' GROUP BY a.status")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
