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
z('contagem 11h', "SELECT passo, modo, n FROM funil_uso WHERE dia='2026-12-24' ORDER BY passo, modo")
z('esquema avisos_ev', "SELECT sql FROM sqlite_master WHERE name='avisos_ev'")
z('avisos natal', "SELECT chave, COUNT(*) AS n FROM avisos_ev WHERE chave LIKE 'natal26%' GROUP BY chave")
z('avisos por chave hoje', "SELECT chave, COUNT(*) AS n FROM avisos_ev WHERE chave LIKE '%2026-12-24%' GROUP BY chave")
z('presente por via', "SELECT via, COUNT(*) AS n, MAX(datetime((em-14400000)/1000,'unixepoch')) AS ultimo FROM natal_presente GROUP BY via")
z('presente por hora', "SELECT strftime('%H',(em-14400000)/1000,'unixepoch') AS h, SUM(via='casa') AS casa, SUM(via='convite') AS convite, SUM(via='passe') AS passe FROM natal_presente GROUP BY h ORDER BY h")
z('convites usados', "SELECT COUNT(*) AS entradas, COUNT(DISTINCT padrinho) AS padrinhos FROM natal_presente WHERE via='convite'")
z('convites criados', "SELECT tipo, COUNT(*) AS n FROM natal_convite GROUP BY tipo")
z('erros', "SELECT SUM(EXISTS(SELECT 1 FROM jogadores_nome j WHERE j.aparelho=n.aparelho AND j.menor=1)) AS menor, SUM(EXISTS(SELECT 1 FROM bloqueios j WHERE j.aparelho=n.aparelho)) AS bloqueado, SUM(n.via<>'passe' AND n.ate_antes > n.em) AS tinha_plano, SUM(via<>'passe' AND ate<>1798775999999) AS ate_errado FROM natal_presente n")
z('abriram por hora', "SELECT dia, hora, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia IN ('2026-12-24','2026-12-23','2026-12-17') AND hora BETWEEN 7 AND 11 GROUP BY dia, hora ORDER BY dia, hora")
z('abriram e nao ganharam', "SELECT SUM(m.menor=1) AS menor, SUM(COALESCE(m.menor,0)=0 AND (j.primeiro IS NULL OR j.primeiro>=1798084800000)) AS novo_sem_convite, SUM(COALESCE(m.menor,0)=0 AND j.primeiro<1798084800000) AS antigo, COUNT(*) AS total FROM (SELECT DISTINCT aparelho FROM acessos_hora WHERE dia='2026-12-24' AND aparelho NOT LIKE 'teste-%') a LEFT JOIN jogadores j ON j.aparelho=a.aparelho LEFT JOIN jogadores_nome m ON m.aparelho=a.aparelho WHERE NOT EXISTS(SELECT 1 FROM natal_presente g WHERE g.aparelho=a.aparelho) AND NOT EXISTS(SELECT 1 FROM planos p WHERE p.aparelho=a.aparelho AND p.ate>(CAST(strftime('%s','now') AS INTEGER)*1000))")
z('abriram hoje', "SELECT COUNT(*) AS n FROM (SELECT DISTINCT aparelho FROM acessos_hora WHERE dia='2026-12-24' AND aparelho NOT LIKE 'teste-%')")
z('compras hoje', "SELECT produto, COUNT(*) AS n FROM pedidos WHERE status='pago' AND pago_em>=1798084800000 GROUP BY produto")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
