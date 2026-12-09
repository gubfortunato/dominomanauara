# 09/12 (dono: Reels com os feedbacks positivos): só SELECT. As frases de quem marcou "pode mostrar com o apelido no
# Instagram" na opinião pedida na tela (a Privacidade só permite publicar essas) e, das outras, só contagens. Sai criptografado.
import json, subprocess, sys
OUT = sys.argv[1]
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
L = ['== depoimentos com autorização para o Instagram']
L.append(json.dumps(q("SELECT id, criado_em, nome, tipo, status, texto FROM mensagens WHERE texto LIKE '%pode mostrar com o apelido no Instagram%' ORDER BY criado_em"), ensure_ascii=False))
L.append('== contagens (sem texto)')
L.append(json.dumps(q("SELECT tipo, COUNT(*) AS n, SUM(texto LIKE '%Tô gostando muito%') AS gostando_muito, SUM(texto LIKE '%pode mostrar com o apelido%') AS autorizou FROM mensagens GROUP BY tipo"), ensure_ascii=False))
open(OUT, 'a').write('\n'.join(L) + '\n')
