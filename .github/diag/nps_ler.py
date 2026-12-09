# 09/12 (dono: "verifique as mensagens que recebemos no NPS e vamos avaliar o que vamos implantar"): só SELECT. As respostas
# do NPS sem o código do aparelho (só se a pessoa topou conversar). Sai criptografado.
import json, subprocess, sys
OUT = sys.argv[1]
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
L = ['== nps: respostas (sem aparelho)']
L.append(json.dumps(q("SELECT criado, nota, classe, versao, socio, gatilho, completo, status, obs, respondido, aparelho IS NOT NULL AS topou, q FROM nps ORDER BY criado"), ensure_ascii=False))
L.append('== nps: perguntas mostradas por gatilho')
L.append(json.dumps(q("SELECT gatilho, socio, SUM(n) AS n FROM nps_visto GROUP BY gatilho, socio"), ensure_ascii=False))
open(OUT, 'a').write('\n'.join(L) + '\n')
