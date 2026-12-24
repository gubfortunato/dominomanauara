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
z('presenca agora', "SELECT modo, COUNT(*) AS n, SUM(menor) AS menores, SUM(aparelho IN (SELECT aparelho FROM jogadores WHERE primeiro >= 1798084800000)) AS novos_hoje, SUM(aparelho IN (SELECT aparelho FROM natal_presente)) AS com_presente, SUM(aparelho IN (SELECT aparelho FROM planos WHERE ate > 1798140000000)) AS com_plano FROM presenca WHERE tela='game' AND visto_em > (CAST(strftime('%s','now') AS INTEGER)*1000 - 120000) GROUP BY modo")
z('telas agora', "SELECT tela, modo, COUNT(*) AS n FROM presenca WHERE visto_em > (CAST(strftime('%s','now') AS INTEGER)*1000 - 120000) GROUP BY tela, modo ORDER BY n DESC")
z('total e soma por aparelho', 'SELECT v.dia, v.partidas AS vivo, (SELECT SUM(n) FROM partidas_dia p WHERE p.dia=v.dia) AS soma, (SELECT COUNT(*) FROM partidas_dia p WHERE p.dia=v.dia) AS aparelhos FROM vivo_dia v ORDER BY v.dia DESC LIMIT 14')
z('rapida e amigos sem plano', "SELECT dia, SUM(publicas) AS rapida, SUM(partidas) AS amigos, COUNT(*) AS aparelhos FROM limites WHERE dia >= '2026-12-14' AND aparelho NOT IN (SELECT aparelho FROM natal_presente) AND aparelho NOT IN (SELECT aparelho FROM planos WHERE ate > 1797000000000) GROUP BY dia ORDER BY dia DESC")
z('offline sem plano', 'SELECT dia, SUM(n) AS offline, SUM(n>0) AS aparelhos FROM offline_uso WHERE aparelho NOT IN (SELECT aparelho FROM natal_presente) AND aparelho NOT IN (SELECT aparelho FROM planos WHERE ate > 1797000000000) GROUP BY dia ORDER BY dia DESC')
z('novos por dia', "SELECT date((primeiro-14400000)/1000,'unixepoch') AS dia, COUNT(*) AS novos, SUM(maos>0 OR partidas>0) AS jogaram, SUM(partidas>0) AS fim, SUM(aparelho IN (SELECT aparelho FROM ranking WHERE periodo='2026-12')) AS online_fim FROM jogadores WHERE semente=0 AND primeiro >= 1798084800000-10*86400000 GROUP BY dia ORDER BY dia DESC")
z('online hoje', "SELECT COUNT(*) AS aparelhos, SUM(aparelho IN (SELECT aparelho FROM natal_presente)) AS com_presente FROM ranking WHERE periodo='2026-12' AND atualizado >= 1798084800000")
z('pico por hora', "SELECT dia, hora, maximo FROM pico_hora WHERE dia IN ('2026-12-24','2026-12-23','2026-12-22','2026-12-17') AND hora BETWEEN 8 AND 23 ORDER BY hora, dia")
z('tempo', "SELECT dia,k,n FROM tempo_uso WHERE dia>='2026-12-21' ORDER BY dia DESC,k")
z('abandonos', "SELECT dia, COUNT(*) AS aparelhos, SUM(n) AS n FROM abandonos WHERE dia>='2026-12-17' GROUP BY dia ORDER BY dia DESC")
z('ontem ate agora', "SELECT dia, COUNT(DISTINCT aparelho) AS aparelhos FROM acessos_hora WHERE dia>='2026-12-14' AND hora<=16 GROUP BY dia ORDER BY dia DESC")

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
