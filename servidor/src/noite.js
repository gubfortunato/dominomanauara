// 02/12 (pedido do dono): Noites de Sábado. Todo sábado, das 22h às 4h de domingo (Manaus), a calçada vira balada: quem não é
// sócio tem 10 partidas na mesa rápida, contadas à parte das do dia (pela noite inteira, sem zerar à meia-noite), o sócio ganha
// moral em dobro (no app) e cada partida online inteira conta no Placar da Noite: partidas, vitórias e galos, como no Placar do
// Intervalo. Quem conta é o servidor (não dá para inventar do celular). Menor de 18 não aparece. O resultado fica até domingo,
// 22h (o fim do Domingão).
import { perfis } from './ranking.js';
import { noiteHora, noiteDia } from './planos.js';
const MANAUS = 4 * 3600000, DIA = 86400000;
const manaus = t => new Date(t - MANAUS);
const diaM = t => manaus(t).toISOString().slice(0, 10);
const agoraDe = env => Number(env && env.COPA_AGORA) || Date.now();   // COPA_AGORA: só nos testes
// NOITE_TESTE = '1' liga a noite agora (só no teste local)
export const noiteValendo = env => (env && env.NOITE_TESTE === '1') || noiteHora(agoraDe(env));
const idOk = v => /^[a-z0-9-]{8,40}$/i.test(String(v || ''));

// fim de partida online na noite: soma para cada um que jogou a partida inteira (quem: quemContaNoRanking; galos por cadeira)
export async function anotarNoite(env, m, quem) {
  const agora = agoraDe(env), dia = noiteDia(agora);
  for (const q of quem || []) {
    if (!idOk(q.id) || q.menor) continue;
    const p = (m.cad || []).findIndex(c => c && c.id === q.id), g = p >= 0 && m.sxG ? Math.min(6, m.sxG[p] || 0) : 0;
    try {
      await env.DB.prepare(`INSERT INTO noite_placar (dia, aparelho, nome, partidas, vitorias, galos, em) VALUES (?, ?, ?, 1, ?, ?, ?)
        ON CONFLICT (dia, aparelho) DO UPDATE SET nome = excluded.nome, partidas = partidas + 1, vitorias = vitorias + excluded.vitorias, galos = galos + excluded.galos, em = excluded.em`)
        .bind(dia, q.id, String(q.nome || '').slice(0, 24), q.ganhou ? 1 : 0, g, agora).run();
    } catch (e) {}
  }
}
// GET /noite/placar?id=: das 22h de sábado às 4h, o desta noite (ao vivo); depois, até domingo às 22h, o resultado; nos outros
// horários, nada
export async function noitePlacar(env, url, h, origin) {
  const agora = agoraDe(env), d = manaus(agora), ws = d.getUTCDay(), hr = d.getUTCHours();
  let dia = null, aoVivo = false;
  if (noiteValendo(env)) { dia = noiteDia(agora); aoVivo = true; }
  else if (ws === 0 && hr >= 4 && hr < 22) dia = diaM(agora - DIA);
  if (!dia) return h.json({ dia: null }, 200, origin);
  let top = [], eu = null;
  try {
    top = (await env.DB.prepare('SELECT aparelho, nome, partidas, vitorias, galos FROM noite_placar WHERE dia = ? AND vitorias > 0 ORDER BY vitorias DESC, galos DESC, partidas ASC, em ASC LIMIT 10').bind(dia).all()).results || [];
    const id = url.searchParams.get('id') || '';
    if (idOk(id)) {
      const r = await env.DB.prepare('SELECT nome, partidas, vitorias, galos, em FROM noite_placar WHERE dia = ? AND aparelho = ?').bind(dia, id).first();
      if (r && r.vitorias > 0) {
        const acima = await env.DB.prepare('SELECT COUNT(*) AS n FROM noite_placar WHERE dia = ? AND vitorias > 0 AND (vitorias > ? OR (vitorias = ? AND (galos > ? OR (galos = ? AND (partidas < ? OR (partidas = ? AND em < ?))))))')
          .bind(dia, r.vitorias, r.vitorias, r.galos, r.galos, r.partidas, r.partidas, r.em).first();
        eu = { pos: ((acima && acima.n) || 0) + 1, vitorias: r.vitorias, galos: r.galos, partidas: r.partidas };
      }
    }
  } catch (e) {}
  let pf = new Map(); try { pf = await perfis(env, top.map(x => x.aparelho)); } catch (e) {}   // avatar (ou foto) e a ★ de sócio
  return h.json({ dia, aoVivo, top: top.map(x => Object.assign({ nome: x.nome, vitorias: x.vitorias, galos: x.galos, partidas: x.partidas }, pf.get(x.aparelho) || {})), eu }, 200, origin);
}
