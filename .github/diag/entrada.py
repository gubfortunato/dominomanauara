# 02/12 (só leitura): onde param os novos que não jogam nenhuma mão. Pela última tela que o app avisou (a lista "no app agora"
# guarda 1 dia) e se fizeram o perfil (apelido). Só contagens.
import json, subprocess, sys
OUT = sys.argv[1]; L = ['== entrada: onde param os novos (só contagens)']
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout)[-300:]}]
AG = "(strftime('%s','now') * 1000)"
BASE = f"FROM jogadores j LEFT JOIN presenca p ON p.aparelho = j.aparelho WHERE j.semente = 0 AND j.primeiro >= {AG} - 24 * 3600000"
L.append('== chegaram nas últimas 24 h: jogaram alguma mão x não, com a última tela vista e se têm apelido')
L.append(json.dumps(q(f"""SELECT j.jogou, COALESCE(p.tela, '(sem registro)') AS ultima_tela, (p.nome IS NOT NULL OR p.menor = 1) AS fez_perfil, COUNT(*) AS n
  {BASE} GROUP BY j.jogou, ultima_tela, fez_perfil ORDER BY j.jogou, n DESC""")))
L.append('== quanto tempo ficaram (último aviso - chegada), dos que não jogaram')
L.append(json.dumps(q(f"""SELECT CASE WHEN j.ultimo - j.primeiro < 60000 THEN 'menos de 1 min' WHEN j.ultimo - j.primeiro < 300000 THEN '1-5 min' WHEN j.ultimo - j.primeiro < 1800000 THEN '5-30 min' ELSE '30+ min' END AS ficou, COUNT(*) AS n
  {BASE} AND j.jogou = 0 GROUP BY ficou ORDER BY MIN(j.ultimo - j.primeiro)""")))
L.append('== 30 dias: dos que não jogaram, quantos fizeram o perfil (apelido guardado; menor não guarda)')
L.append(json.dumps(q(f"""SELECT j.jogou, (n.aparelho IS NOT NULL) AS tem_apelido, COUNT(*) AS n FROM jogadores j LEFT JOIN jogadores_nome n ON n.aparelho = j.aparelho
  WHERE j.semente = 0 AND j.primeiro >= {AG} - 30 * 86400000 GROUP BY j.jogou, tem_apelido""")))
L.append('== 30 dias: dos que não jogaram e têm apelido, quantos têm o MESMO apelido num outro aparelho que jogou (provável troca Safari → app instalado)')
L.append(json.dumps(q(f"""SELECT COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM jogadores_nome n2 JOIN jogadores j2 ON j2.aparelho = n2.aparelho
    WHERE n2.nome = n.nome AND n2.aparelho != n.aparelho AND j2.jogou = 1 AND ABS(j2.primeiro - j.primeiro) < 2 * 86400000)) AS mesmo_apelido_jogou
  FROM jogadores j JOIN jogadores_nome n ON n.aparelho = j.aparelho WHERE j.semente = 0 AND j.jogou = 0 AND j.primeiro >= {AG} - 30 * 86400000""")))
open(OUT, 'a').write('\n'.join(L) + '\n')
