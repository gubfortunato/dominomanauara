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
z('chamados entre os dois', "SELECT datetime((em-14400000)/1000,'unixepoch') AS em, tipo, frase, estado, (de=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1)) AS do_denunciado FROM rede_chamados WHERE (de=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1) AND para=(SELECT de FROM rede_bloq ORDER BY em DESC LIMIT 1)) OR (de=(SELECT de FROM rede_bloq ORDER BY em DESC LIMIT 1) AND para=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1)) ORDER BY em DESC LIMIT 30")
z('denunciado: chamados a todos', "SELECT tipo, frase, estado, COUNT(*) AS n, COUNT(DISTINCT para) AS pessoas, datetime((MIN(em)-14400000)/1000,'unixepoch') AS primeiro, datetime((MAX(em)-14400000)/1000,'unixepoch') AS ultimo FROM rede_chamados WHERE de=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1) GROUP BY tipo, frase, estado")
z('denunciado: pedidos', "SELECT estado, COUNT(*) AS n, datetime((MIN(em)-14400000)/1000,'unixepoch') AS primeiro, datetime((MAX(em)-14400000)/1000,'unixepoch') AS ultimo FROM rede_pedidos WHERE de=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1) GROUP BY estado")
z('denunciado: conta', "SELECT (SELECT COUNT(*) FROM rede_amigos WHERE a=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1) OR b=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1)) AS amigos, (SELECT COUNT(*) FROM rede_bloq WHERE para=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1)) AS bloqueado_por, (SELECT COUNT(*) FROM bloqueios WHERE aparelho=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1)) AS bloqueado_adm, (SELECT COUNT(*) FROM planos WHERE aparelho=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1) AND ate>CAST(strftime('%s','now') AS INTEGER)*1000) AS com_plano, (SELECT datetime((primeiro-14400000)/1000,'unixepoch') FROM jogadores WHERE aparelho=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1)) AS desde, (SELECT COUNT(*) FROM papo_denuncias WHERE autor=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1)) AS papo_denunciado, (SELECT partidas FROM jogadores WHERE aparelho=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1)) AS partidas")
z('encontros dos dois', "SELECT juntos, (va+vb) AS contra, datetime((em-14400000)/1000,'unixepoch') AS ultimo FROM rede_encontros WHERE (a=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1) AND b=(SELECT de FROM rede_bloq ORDER BY em DESC LIMIT 1)) OR (a=(SELECT de FROM rede_bloq ORDER BY em DESC LIMIT 1) AND b=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1))")
z('denunciante', "SELECT (SELECT COUNT(*) FROM rede_bloq WHERE de=(SELECT de FROM rede_bloq ORDER BY em DESC LIMIT 1)) AS bloqueou, (SELECT COUNT(*) FROM rede_chamados WHERE para=(SELECT de FROM rede_bloq ORDER BY em DESC LIMIT 1)) AS recebeu_chamados, (SELECT COUNT(DISTINCT de) FROM rede_chamados WHERE para=(SELECT de FROM rede_bloq ORDER BY em DESC LIMIT 1)) AS de_quantos, (SELECT COUNT(*) FROM rede_pedidos WHERE para=(SELECT de FROM rede_bloq ORDER BY em DESC LIMIT 1)) AS pedidos_recebidos, (SELECT COUNT(*) FROM rede_amigos WHERE a=(SELECT de FROM rede_bloq ORDER BY em DESC LIMIT 1) OR b=(SELECT de FROM rede_bloq ORDER BY em DESC LIMIT 1)) AS amigos")
z('uso da rede, para comparar', "SELECT tipo, COUNT(*) AS n, COUNT(DISTINCT de) AS quem, MAX(x) AS maior_de_um_para_um FROM (SELECT tipo, de, COUNT(*) OVER (PARTITION BY de, para, tipo) AS x FROM rede_chamados) GROUP BY tipo")
z('mesmo nome em outros aparelhos', "SELECT COUNT(*) AS n FROM jogadores_nome WHERE lower(nome)=(SELECT lower(nome) FROM jogadores_nome WHERE aparelho=(SELECT para FROM rede_bloq ORDER BY em DESC LIMIT 1))")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
