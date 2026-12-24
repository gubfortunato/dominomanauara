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
z('estante no progresso', "SELECT SUM(dados LIKE '%dmz-estante%') AS com_estante, COUNT(*) AS copias FROM progresso WHERE atualizado>=1798084800000")
z('compras 23/12 por hora', "SELECT produto, COUNT(*) AS n, SUM(EXISTS(SELECT 1 FROM pedidos o WHERE o.aparelho=d.aparelho AND o.status='pago' AND o.pago_em<d.pago_em)) AS ja_tinha_comprado FROM pedidos d WHERE status='pago' AND pago_em>=1798084800000-86400000 AND pago_em<1798084800000 GROUP BY produto")
z('compras ontem 0 as 8', "SELECT produto, COUNT(*) AS n, SUM(EXISTS(SELECT 1 FROM pedidos o WHERE o.aparelho=d.aparelho AND o.status='pago' AND o.pago_em<d.pago_em)) AS ja_tinha_comprado FROM pedidos d WHERE status='pago' AND pago_em>=1798084800000-86400000 AND pago_em<1798084800000-86400000+28800000 GROUP BY produto")
z('compras hoje', "SELECT status, COUNT(*) AS n FROM pedidos WHERE criado_em>=1798084800000 GROUP BY status")
z('presentes de quem ja foi socio', "SELECT SUM(EXISTS(SELECT 1 FROM pedidos o WHERE o.aparelho=n.aparelho AND o.status='pago')) AS ja_pagou_antes, COUNT(*) AS n FROM natal_presente n WHERE via='casa'")
z('jogaram depois do presente', "SELECT COUNT(*) AS n FROM natal_presente n WHERE via<>'passe' AND EXISTS(SELECT 1 FROM partidas_dia d WHERE d.dia='2026-12-24' AND d.aparelho=n.aparelho)")
z('quem vai receber aviso presente', "SELECT COUNT(DISTINCT a.endpoint) AS n FROM avisos a JOIN avisos_id i ON i.endpoint=a.endpoint JOIN jogadores j ON j.aparelho=i.aparelho WHERE j.primeiro<1798084800000 AND i.aparelho NOT IN (SELECT aparelho FROM bloqueios) AND i.aparelho NOT IN (SELECT aparelho FROM jogadores_nome WHERE menor=1) AND NOT EXISTS (SELECT 1 FROM avisos_id i2 JOIN planos p ON p.aparelho=i2.aparelho WHERE i2.endpoint=a.endpoint AND p.ate>CAST(strftime('%s','now') AS INTEGER)*1000) AND NOT EXISTS (SELECT 1 FROM natal_presente n WHERE n.aparelho=i.aparelho)")
z('quem vai receber aviso embaixador', "SELECT COUNT(DISTINCT a.endpoint) AS n FROM avisos a JOIN avisos_id i ON i.endpoint=a.endpoint JOIN planos p ON p.aparelho=i.aparelho WHERE p.ate>CAST(strftime('%s','now') AS INTEGER)*1000 AND (EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho=p.aparelho AND d.status='pago') OR EXISTS (SELECT 1 FROM cortesias c WHERE c.aparelho=p.aparelho))")
z('funil passos de hoje', "SELECT passo, SUM(n) AS n FROM funil_uso WHERE dia='2026-12-24' GROUP BY passo ORDER BY n DESC LIMIT 40")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
