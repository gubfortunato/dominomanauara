// 16/12 (dono: "o ranking do Happy Hour igual ao dos outros eventos"): Placar do Happy Hour. Toda sexta, das 17h às 20h (Manaus),
// cada partida online inteira conta no placar: partidas, vitórias e galos, como no Placar do Intervalo e no da Sexta.
// Quem conta é o servidor (não dá para inventar do celular). Menor de 18 não aparece. O resultado fica até começar o próximo
// evento, a Sexta da Calçada, às 20h.
import { perfis } from './ranking.js';
const MANAUS = 4 * 3600000;
const manaus = t => new Date(t - MANAUS);
const diaM = t => manaus(t).toISOString().slice(0, 10);
const agoraDe = env => Number(env && env.COPA_AGORA) || Date.now();   // COPA_AGORA: só nos testes
export function hhAgora(t) { const d = manaus(t || Date.now()), h = d.getUTCHours(); return d.getUTCDay() === 5 && h >= 17 && h < 20 && !/^(2026-12-25|2027-01-01)$/.test(diaM(t || Date.now())); }   // 24/12 (dono): em 25/12/2026 e 01/01/2027 não tem
// HH_TESTE = '1' liga o Happy Hour agora (só no teste local)
export const hhValendo = env => (env && env.HH_TESTE === '1') || hhAgora(agoraDe(env));
const idOk = v => /^[a-z0-9-]{8,40}$/i.test(String(v || ''));

// fim de partida online no Happy Hour: soma para cada um que jogou a partida inteira (quem: quemContaNoRanking; galos por cadeira)
export async function anotarHH(env, m, quem) {
  const agora = agoraDe(env), dia = diaM(agora);
  for (const q of quem || []) {
    if (!idOk(q.id) || q.menor) continue;
    const p = (m.cad || []).findIndex(c => c && c.id === q.id), g = p >= 0 && m.sxG ? Math.min(6, m.sxG[p] || 0) : 0;
    try {
      await env.DB.prepare(`INSERT INTO hh_placar (dia, aparelho, nome, partidas, vitorias, galos, em) VALUES (?, ?, ?, 1, ?, ?, ?)
        ON CONFLICT (dia, aparelho) DO UPDATE SET nome = excluded.nome, partidas = partidas + 1, vitorias = vitorias + excluded.vitorias, galos = galos + excluded.galos, em = excluded.em`)
        .bind(dia, q.id, String(q.nome || '').slice(0, 24), q.ganhou ? 1 : 0, g, agora).run();
    } catch (e) {}
  }
}
// GET /hh/placar?id=: na sexta, das 17h às 20h, o de hoje, ao vivo; fora disso, nada (às 20h começa a Sexta da Calçada)
export async function hhPlacar(env, url, h, origin) {
  const agora = agoraDe(env);
  const dia = env.HH_TESTE === '1' || hhAgora(agora) ? diaM(agora) : null;
  if (!dia) return h.json({ dia: null }, 200, origin);
  let top = [], eu = null;
  try {
    top = (await env.DB.prepare('SELECT aparelho, nome, partidas, vitorias, galos FROM hh_placar WHERE dia = ? AND vitorias > 0 ORDER BY vitorias DESC, galos DESC, partidas ASC, em ASC LIMIT 10').bind(dia).all()).results || [];
    const id = url.searchParams.get('id') || '';
    if (idOk(id)) {
      const r = await env.DB.prepare('SELECT nome, partidas, vitorias, galos, em FROM hh_placar WHERE dia = ? AND aparelho = ?').bind(dia, id).first();
      if (r && r.vitorias > 0) {
        const acima = await env.DB.prepare('SELECT COUNT(*) AS n FROM hh_placar WHERE dia = ? AND vitorias > 0 AND (vitorias > ? OR (vitorias = ? AND (galos > ? OR (galos = ? AND (partidas < ? OR (partidas = ? AND em < ?))))))')
          .bind(dia, r.vitorias, r.vitorias, r.galos, r.galos, r.partidas, r.partidas, r.em).first();
        eu = { pos: ((acima && acima.n) || 0) + 1, vitorias: r.vitorias, galos: r.galos, partidas: r.partidas };
      }
    }
  } catch (e) {}
  let pf = new Map(); try { pf = await perfis(env, top.map(x => x.aparelho)); } catch (e) {}   // avatar (ou foto) e a ★ de sócio
  return h.json({ dia, aoVivo: true, top: top.map(x => Object.assign({ nome: x.nome, vitorias: x.vitorias, galos: x.galos, partidas: x.partidas }, pf.get(x.aparelho) || {})), eu }, 200, origin);
}
