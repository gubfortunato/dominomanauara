# 21/12: como terminou o Desafio das Confrarias. Só SELECT. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
add('quinta_placar', q("SELECT * FROM quinta_placar ORDER BY rowid DESC LIMIT 10"))
add('funil: quinta', q("SELECT * FROM funil_uso WHERE evento LIKE '%quinta%' ORDER BY dia DESC LIMIT 60"))
add('colunas do funil', q("SELECT name FROM pragma_table_info('funil_uso')"))
add('noites 20h às 23h: pessoas com o app aberto', q("SELECT dia, COUNT(DISTINCT aparelho) AS pessoas FROM acessos_hora WHERE hora IN (20, 21, 22) AND dia >= '2026-12-07' GROUP BY dia ORDER BY dia"))
add('pico por hora', q("SELECT dia, hora, maximo FROM pico_hora WHERE dia >= '2026-12-08' AND hora IN (20, 21, 22) ORDER BY dia, hora"))
add('placares dos eventos: pessoas e partidas por noite', q("SELECT 'intervalo' AS ev, dia, COUNT(*) AS pessoas, SUM(partidas) AS partidas FROM intervalo_placar GROUP BY dia UNION ALL SELECT 'segunda', dia, COUNT(*), SUM(partidas) FROM segunda_placar GROUP BY dia UNION ALL SELECT 'sexta', dia, COUNT(*), SUM(partidas) FROM sexta_placar GROUP BY dia UNION ALL SELECT 'quarta', dia, COUNT(*), SUM(vitorias) FROM quarta_duplas GROUP BY dia"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
