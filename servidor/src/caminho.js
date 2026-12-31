// 31/12 (Plano 2.500): o caminho do sócio novo. Quem joga 6 dias ou mais nos primeiros 10 depois de pagar continua sócio em 71% dos casos;
// quem joga menos, em 30% (medido em 31/12, 172 sócios de novembro). Conta os dias com partida completa, a partir da primeira compra de 1 mês ou mais.
const DIA = 86400000, MANAUS = 4 * 3600000;
export const CAMINHO_DIAS = 10, CAMINHO_META = 6;
const dia = t => new Date(t - MANAUS).toISOString().slice(0, 10);
export async function caminhoDe(env, aparelho, agora) {
  agora = agora || Date.now();
  const p = await env.DB.prepare("SELECT MIN(pago_em) AS d FROM pedidos WHERE aparelho = ? AND status = 'pago' AND produto NOT IN ('aps', 'apq')").bind(aparelho).first();
  if (!p || !p.d) return null;
  const de = dia(p.d), ate = dia(p.d + (CAMINHO_DIAS - 1) * DIA), hoje = dia(agora);
  if (hoje > ate) return null;
  const c = await env.DB.prepare('SELECT COUNT(*) AS dias, COALESCE(SUM(n), 0) AS partidas, MAX(CASE WHEN dia = ? THEN 1 ELSE 0 END) AS hoje FROM partidas_dia WHERE aparelho = ? AND dia BETWEEN ? AND ? AND n > 0').bind(hoje, aparelho, de, ate).first();
  const dias = (c && c.dias) || 0, jogou = !!(c && c.hoje), restam = Math.round((Date.parse(ate) - Date.parse(hoje)) / DIA) + (jogou ? 0 : 1);
  if (dias + restam < CAMINHO_META) return null;   // não dá mais tempo de completar: o cartão some, sem cobrar
  return { de, ate, dias, partidas: (c && c.partidas) || 0, hoje: jogou, meta: CAMINHO_META };
}
// A conta de teste do dono: cada partida de hoje vale um dia (ele vê o caminho inteiro na mesma hora) e recomeça todo dia, sem precisar de compra
export async function caminhoTeste(env, aparelho, agora) {
  agora = agora || Date.now(); const de = dia(agora);
  const c = await env.DB.prepare('SELECT n FROM partidas_dia WHERE aparelho = ? AND dia = ?').bind(aparelho, de).first(), n = (c && c.n) || 0;
  return { de, ate: dia(agora + (CAMINHO_DIAS - 1) * DIA), dias: Math.min(CAMINHO_META, n), partidas: n, hoje: false, meta: CAMINHO_META, teste: true };
}
// 31/12 14h32 (dono: "2 sim"): um aviso só para o sócio novo que passou 2 dias inteiros sem jogar e ainda consegue completar os 6. Sai na rodada
// do evento do dia (12h, de segunda a sexta; de manhã no sábado e no domingo) e fica no lugar do aviso do evento: ninguém recebe um a mais
export function textoCaminho(n, meta, ate, hoje) {
  const d = ate.slice(8, 10) + '/' + ate.slice(5, 7);
  if (!n) return { titulo: 'Sua cadeira tá guardada', texto: `A turma tá te esperando. Uma partida hoje já vira a primeira das ${meta} carroças. Vale até ${d}.`, url: '/' };
  if (n === meta - 1) return { titulo: 'Falta só uma carroça 👏', texto: `Você já virou ${n} de ${meta}. Uma partida ${ate === hoje ? 'hoje' : 'até ' + d} e a cadeira é sua.`, url: '/' };
  return { titulo: n * 2 < meta ? 'Você começou bem 👏' : n * 2 === meta ? 'Você já está na metade 👏' : 'Você está quase lá 👏', texto: `Já virou ${n} de ${meta} carroças. Uma partida hoje vira mais uma, e a cadeira fica mais perto de ser sua. Vale até ${d}.`, url: '/' };
}
export async function avisosCaminho(env, agora) {
  const m = new Date(agora - MANAUS), h = m.getUTCHours(), s = m.getUTCDay(), hoje = dia(agora);
  if (!(s === 0 ? h >= 9 && h < 12 : s === 6 ? h === 10 || h === 11 : h >= 12 && h < 16)) return [];
  const { results } = await env.DB.prepare(`SELECT p.aparelho, MIN(p.pago_em) AS d, (SELECT MAX(j.dia) FROM partidas_dia j WHERE j.aparelho = p.aparelho AND j.n > 0) AS ultimo
    FROM pedidos p JOIN planos pl ON pl.aparelho = p.aparelho AND pl.ate > ?
    WHERE p.status = 'pago' AND p.produto NOT IN ('aps', 'apq') AND EXISTS (SELECT 1 FROM avisos_id i WHERE i.aparelho = p.aparelho)
      AND NOT EXISTS (SELECT 1 FROM bloqueios b WHERE b.aparelho = p.aparelho) AND NOT EXISTS (SELECT 1 FROM jogadores_nome n WHERE n.aparelho = p.aparelho AND n.menor = 1)
    GROUP BY p.aparelho HAVING MIN(p.pago_em) >= ? LIMIT 200`).bind(agora, agora - CAMINHO_DIAS * DIA).all();
  const out = [], parado = dia(agora - 3 * DIA), falta = ate => Math.round((Date.parse(ate) - Date.parse(hoje)) / DIA) + 1;
  for (const x of results || []) {
    const de = dia(x.d); if ((x.ultimo && x.ultimo > de ? x.ultimo : de) > parado) continue;
    const c = await caminhoDe(env, x.aparelho, agora); if (!c || c.dias >= c.meta || falta(c.ate) < c.meta - c.dias) continue;
    out.push({ chave: 'cm6:' + de, msg: textoCaminho(c.dias, c.meta, c.ate, hoje), para: { aparelhos: [x.aparelho] }, caixa: false, noLugar: true });
  }
  return out;
}
