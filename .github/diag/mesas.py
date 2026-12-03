# 03/12 (só leitura; dono: "Muitas mesas abertas e muitos lugares nas mesas"): retrato das mesas rápidas agora (só números,
# sem nomes) e quantas mesas novas foram abertas por hora (hoje e nos 3 dias antes, para comparar).
import json, subprocess, sys, time, urllib.request
OUT = sys.argv[1]; L = ['== mesas rápidas (só números)']; API = 'https://api.gubfort.workers.dev'
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def get(p):
    try:
        rq = urllib.request.Request(API + p, headers={'origin': 'https://dominomanauara.com.br', 'user-agent': 'diag'})
        return json.loads(urllib.request.urlopen(rq, timeout=20).read().decode())
    except Exception as e: return {'erro': str(e)[:200]}
A = int(time.time() * 1000); H = 3600000
L.append('== agora ' + time.strftime('%d/%m %H:%M', time.gmtime((A - 4 * H) / 1000)) + ' (Manaus)')
v = get('/vivo/mesas'); ms = v.get('mesas', []) if isinstance(v, dict) else []
pub = [m for m in ms if m.get('publica')]
def gente(m): return sum(1 for c in (m.get('cad') or []) if c and not c.get('bot'))
dist = {}
for m in pub:
    k = f"{gente(m)} pessoa(s), {m.get('livres', 0)} livre(s)"; dist[k] = dist.get(k, 0) + 1
L.append('== na Calçada agora'); L.append(json.dumps({'mesas_rapidas': len(pub), 'com_os_amigos': len(ms) - len(pub), 'pessoas_nas_rapidas': sum(gente(m) for m in pub),
  'com_lugar_livre': sum(1 for m in pub if (m.get('livres') or 0) > 0), 'distribuicao': dist, 'erro': v.get('erro') if isinstance(v, dict) else None}, ensure_ascii=False))
L.append('== fila (status)'); L.append(json.dumps(get('/mesa/rapida/status'), ensure_ascii=False))
L.append('== mesas novas por hora (Manaus): hoje e média dos 3 dias antes')
hoje = q(f"SELECT CAST(strftime('%H', (criado_em - 4 * {H}) / 1000, 'unixepoch') AS INTEGER) AS h, COUNT(*) AS n FROM mesas_criadas WHERE criado_em > {A} - (({A} - 4 * {H}) % 86400000) GROUP BY h ORDER BY h")
antes = q(f"SELECT CAST(strftime('%H', (criado_em - 4 * {H}) / 1000, 'unixepoch') AS INTEGER) AS h, ROUND(COUNT(*) / 3.0, 1) AS media FROM mesas_criadas WHERE criado_em BETWEEN {A} - (({A} - 4 * {H}) % 86400000) - 3 * 86400000 AND {A} - (({A} - 4 * {H}) % 86400000) GROUP BY h ORDER BY h")
L.append(json.dumps({'hoje': hoje, 'antes': antes}, ensure_ascii=False))
L.append('== no app agora (10 min), por tela'); L.append(json.dumps(q(f"SELECT tela, modo, COUNT(*) AS n FROM presenca WHERE visto_em > {A - 10 * 60000} GROUP BY tela, modo ORDER BY n DESC LIMIT 12"), ensure_ascii=False))
open(OUT, 'a').write('\n'.join(L) + '\n')
