# 02/12 (só leitura): quantas Turmas escolheram cada símbolo e cada cor do escudo. Só contagens, sem nomes de Turma.
import json, subprocess, sys
OUT = sys.argv[1]; L = ['== escudos das Turmas (só contagens)']
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout)[:200]}]
L.append('== por símbolo'); L.append(json.dumps(q('SELECT simbolo, COUNT(*) AS n FROM turma_escudo GROUP BY simbolo ORDER BY n DESC')))
L.append('== por cor'); L.append(json.dumps(q('SELECT cor, COUNT(*) AS n FROM turma_escudo GROUP BY cor ORDER BY n DESC')))
L.append('== turmas no total'); L.append(json.dumps(q('SELECT COUNT(*) AS n FROM turmas')))
open(OUT, 'a').write('\n'.join(L) + '\n')
