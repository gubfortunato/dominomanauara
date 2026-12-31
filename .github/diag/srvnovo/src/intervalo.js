// 01/12 (pedido do dono): Intervalo da Facul. Em Manaus, a turma da faculdade joga dominó no intervalo das aulas. Toda terça,
// das 20h às 23h (Manaus; 08/12, dono: era até as 22h), a mesa rápida vai até 100 pontos (a partida do intervalo, que conta como as de 200 no ranking e no
// Desafio) e cada partida online inteira conta no Placar do Intervalo: partidas, vitórias e galos, como no Placar da Segunda.
// Quem conta é o servidor (não dá para inventar do celular). Menor de 18 não aparece. O resultado fica na Calçada até começar
// o próximo evento (a Quarta dos Amigos, quarta às 20h).
import { perfis } from './ranking.js';
const MANAUS = 4 * 3600000, DIA = 86400000;
const manaus = t => new Date(t - MANAUS);
const diaM = t => manaus(t).toISOString().slice(0, 10);
const agoraDe = env => Number(env && env.COPA_AGORA) || Date.now();   // COPA_AGORA: só nos testes
export const INTERVALO_ALVO = 100;
export function intervaloAgora(t) { const d = manaus(t || Date.now()), h = d.getUTCHours(); return d.getUTCDay() === 2 && h >= 20 && h < 23; }
// INTERVALO_TESTE = '1' liga o Intervalo agora (só no teste local)
export const intervaloValendo = env => (env && env.INTERVALO_TESTE === '1') || intervaloAgora(agoraDe(env));
const idOk = v => /^[a-z0-9-]{8,40}$/i.test(String(v || ''));

// fim de partida online no Intervalo: soma para cada um que jogou a partida inteira (quem: quemContaNoRanking; galos por cadeira)
export async function anotarIntervalo(env, m, quem) {
  const agora = agoraDe(env), dia = diaM(agora);
  for (const q of quem || []) {
    if (!idOk(q.id) || q.menor) continue;
    const p = (m.cad || []).findIndex(c => c && c.id === q.id), g = p >= 0 && m.sxG ? Math.min(6, m.sxG[p] || 0) : 0;
    try {
      await env.DB.prepare(`INSERT INTO intervalo_placar (dia, aparelho, nome, partidas, vitorias, galos, em) VALUES (?, ?, ?, 1, ?, ?, ?)
        ON CONFLICT (dia, aparelho) DO UPDATE SET nome = excluded.nome, partidas = partidas + 1, vitorias = vitorias + excluded.vitorias, galos = galos + excluded.galos, em = excluded.em`)
        .bind(dia, q.id, String(q.nome || '').slice(0, 24), q.ganhou ? 1 : 0, g, agora).run();
    } catch (e) {}
  }
}
// GET /intervalo/placar?id=: na terça (das 20h), o de hoje (ao vivo até as 23h); depois, até quarta às 20h (quando começa a
// Quarta dos Amigos), o resultado da terça; nos outros dias, nada
export async function intervaloPlacar(env, url, h, origin) {
  const agora = agoraDe(env), d = manaus(agora), ws = d.getUTCDay(), hr = d.getUTCHours();
  let dia = null, aoVivo = false;
  if (env.INTERVALO_TESTE === '1') { dia = diaM(agora); aoVivo = true; }
  else if (ws === 2 && hr >= 20) { dia = diaM(agora); aoVivo = hr < 23; }
  else if (ws === 3 && hr < 20) dia = diaM(agora - DIA);
  if (!dia) return h.json({ dia: null }, 200, origin);
  let top = [], eu = null;
  try {
    top = (await env.DB.prepare('SELECT aparelho, nome, partidas, vitorias, galos FROM intervalo_placar WHERE dia = ? AND vitorias > 0 ORDER BY vitorias DESC, galos DESC, partidas ASC, em ASC LIMIT 10').bind(dia).all()).results || [];
    const id = url.searchParams.get('id') || '';
    if (idOk(id)) {
      const r = await env.DB.prepare('SELECT nome, partidas, vitorias, galos, em FROM intervalo_placar WHERE dia = ? AND aparelho = ?').bind(dia, id).first();
      if (r && r.vitorias > 0) {
        const acima = await env.DB.prepare('SELECT COUNT(*) AS n FROM intervalo_placar WHERE dia = ? AND vitorias > 0 AND (vitorias > ? OR (vitorias = ? AND (galos > ? OR (galos = ? AND (partidas < ? OR (partidas = ? AND em < ?))))))')
          .bind(dia, r.vitorias, r.vitorias, r.galos, r.galos, r.partidas, r.partidas, r.em).first();
        eu = { pos: ((acima && acima.n) || 0) + 1, vitorias: r.vitorias, galos: r.galos, partidas: r.partidas };
      }
    }
  } catch (e) {}
  let pf = new Map(); try { pf = await perfis(env, top.map(x => x.aparelho)); } catch (e) {}   // avatar (ou foto) e a ★ de sócio
  return h.json({ dia, aoVivo, top: top.map(x => Object.assign({ nome: x.nome, vitorias: x.vitorias, galos: x.galos, partidas: x.partidas }, pf.get(x.aparelho) || {})), eu }, 200, origin);
}
