// Ranking da calçada (3.29): quem mais ganha partidas na mesa online, na semana (vira na segunda-feira) e no mês
// (horário de Manaus). Quem conta é a mesa, no servidor: só partidas jogadas do começo ao fim pela pessoa (sem robô
// jogando no lugar dela). Partida offline não entra (fica só no celular, não dá para conferir).
// Fica de fora: menor de 18 (o app avisa; e quem aparece como menor no "No app agora"), quem foi bloqueado e quem pediu
// para não aparecer. Guarda o código do aparelho, o apelido, o avatar desenhado e o nível de cada um, por até 13 meses.
//
// 3.37 (o dono achou que o ranking subia rápido demais e sem emoção: vitória contra robô valia igual a vitória contra
// gente, e perder não custava nada): a partir da semana de 26/10/2026 (e do mês de novembro), o ranking é por PONTOS.
//   vitória contra pessoas (pelo menos uma pessoa do outro lado, que jogou a partida inteira): +3
//   vitória contra robôs: +1, só as 3 primeiras do dia
//   derrota contra pessoas: -1 (nunca abaixo de 0); derrota contra robôs: 0
//   contra a mesma pessoa, só as 5 primeiras partidas do dia valem ponto (para ninguém combinar resultado)
// Desempate: aproveitamento (vitórias ÷ partidas) e, depois, quem chegou primeiro. Semanas e meses que começaram antes
// continuam por vitórias (tabela ranking), para ninguém perder o que já tinha no meio da semana.
// Rei da Calçada: o 1º da semana passada ganha a coroa na mesa online durante a semana seguinte.
// Apelido genérico ("Anonimous", "Jogador"...) não aparece no ranking: a pessoa vê o aviso para escolher um apelido.
import { chaveHall } from './chaves.js';   // 25/11: Duelo entre sócios
import { nomeGenerico, nomeOfensivo } from './motor.js';
import { limitesValem, temPlano } from './planos.js';   // 28/10: ranking completo é dos sócios
import { fotosDe } from './fotos.js';   // 10/11: foto do sócio no lugar do avatar
import { somarCopa } from './copa.js';   // 10/11: Copa dos Sócios (só sócios, de 3 em 3 meses)

const DIA = 86400000, MANAUS = 4 * 3600000;
const idOk = v => /^[a-z0-9-]{8,40}$/i.test(String(v || ''));
const TOP = 20, LER = 300;
const PONTOS_DESDE = Date.parse('2026-10-26T00:00:00-04:00');
export const PTS = { gente: 3, robo: 1, derrota: -1 };
export const ROBO_POR_DIA = 3, PAR_POR_DIA = 5;
const agoraDe = env => Number(env && env.RANKING_AGORA) || Date.now();   // RANKING_AGORA: só nos testes
export function pontosDesde(env) {
  const v = env && env.PONTOS_DESDE;
  return v != null && v !== '' && Number.isFinite(Number(v)) ? Number(v) : PONTOS_DESDE;
}
const diaManaus = t => new Date(t - MANAUS).toISOString().slice(0, 10);
export function periodos(agora) {
  const d = new Date(agora - MANAUS);   // campos UTC = hora de Manaus
  const dia = (d.getUTCDay() + 6) % 7;   // 0 = segunda-feira
  const seg = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate() - dia);
  return {
    sem: 'S' + new Date(seg).toISOString().slice(0, 10), fimSem: seg + 7 * DIA + MANAUS,
    mes: 'M' + d.toISOString().slice(0, 7), fimMes: Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + 1, 1) + MANAUS,
    ano: 'A' + d.getUTCFullYear(), fimAno: Date.UTC(d.getUTCFullYear() + 1, 0, 1) + MANAUS   // 31/12 (dono): o ranking do ano, a partir de 2027
  };
}
// 31/12 (dono: "iniciar um novo ranking pra 2027 a partir do dia 1"): soma os pontos de 1º de janeiro a 31 de dezembro, com as mesmas regras
export const ANO_DESDE = 'A2027';
// quando começa a semana (S2026-10-26), o mês (M2026-11) ou o ano (A2027), no horário de Manaus
function inicio(per) { const s = per.slice(1); return Date.parse((per[0] === 'S' ? s : per[0] === 'A' ? s + '-01-01' : s + '-01') + 'T00:00:00-04:00'); }
export function usaPontos(env, per) { return inicio(per) >= pontosDesde(env); }

// 10/11 (pedido do dono): trava da mesa rápida para quem abandona partidas. A 3ª partida abandonada no dia (com outras
// pessoas na mesa) deixa a pessoa 15 minutos sem entrar na mesa rápida; cada abandono a mais, outros 15 minutos. Guarda
// só o código do aparelho e a contagem do dia, por 2 dias. Mesa com os amigos e jogo offline continuam liberados.
export const ABANDONO = { porDia: 3, trava: 15 * 60000 };
export async function anotarAbandono(env, id) {
  if (!idOk(id)) return;
  const agora = Date.now(), dia = diaManaus(agora);
  await env.DB.prepare('INSERT INTO abandonos (dia, aparelho, n, ultimo) VALUES (?, ?, 1, ?) ON CONFLICT (dia, aparelho) DO UPDATE SET n = n + 1, ultimo = excluded.ultimo')
    .bind(dia, id, agora).run();
}
// -> até quando a mesa rápida está travada para esse aparelho (0 = liberada). Falha do banco não trava ninguém.
export async function travaAbandono(env, id) {
  if (!idOk(id)) return 0;
  try {
    const agora = Date.now();
    const r = await env.DB.prepare('SELECT n, ultimo FROM abandonos WHERE dia = ? AND aparelho = ?').bind(diaManaus(agora), id).first();
    if (!r || r.n < ABANDONO.porDia) return 0;
    const ate = r.ultimo + ABANDONO.trava;
    return ate > agora ? ate : 0;
  } catch (e) { return 0; }
}
export async function limparAbandonos(env) {
  try { await env.DB.prepare('DELETE FROM abandonos WHERE dia < ?').bind(diaManaus(Date.now() - 2 * DIA)).run(); } catch (e) {}
}

// Fim de partida online: quem jogou a partida inteira
// (quem: [{ id, nome, av, nv, menor, ganhou, gente, oponente }]; gente = tinha pessoa do outro lado; oponente = o código dela)
export async function somarRanking(env, quem) {
  const agora = agoraDe(env), { sem, mes, ano } = periodos(agora), dia = diaManaus(agora);
  for (const q of quem) {
    if (!q || !idOk(q.id) || q.menor) continue;
    try { const pr = await env.DB.prepare('SELECT menor FROM presenca WHERE aparelho = ?').bind(q.id).first(); if (pr && pr.menor) continue; } catch (e) {}
    const nome = String(q.nome || 'Jogador').slice(0, 16), av = q.av || null, nv = Math.max(1, Math.min(50, Number(q.nv) || 1));
    for (const per of [sem, mes]) {
      await env.DB.prepare(`INSERT INTO ranking (periodo, aparelho, nome, av, nv, ganhas, jogadas, atualizado) VALUES (?, ?, ?, ?, ?, ?, 1, ?)
          ON CONFLICT (periodo, aparelho) DO UPDATE SET nome = excluded.nome, av = excluded.av, nv = excluded.nv,
          ganhas = ganhas + excluded.ganhas, jogadas = jogadas + 1, atualizado = excluded.atualizado`)
        .bind(per, q.id, nome, av, nv, q.ganhou ? 1 : 0, agora).run();
    }
    const pers = [sem, mes].concat(ano >= ANO_DESDE ? [ano] : []).filter(per => usaPontos(env, per));
    if (!pers.length) continue;
    const gente = !!q.gente && idOk(q.oponente);
    let delta = 0;
    if (gente) {
      const r = await env.DB.prepare('INSERT INTO calcada_par (dia, a, b, n) VALUES (?, ?, ?, 1) ON CONFLICT (dia, a, b) DO UPDATE SET n = n + 1 RETURNING n')
        .bind(dia, q.id, q.oponente).first();
      if (((r && r.n) || 1) <= PAR_POR_DIA) delta = q.ganhou ? PTS.gente : PTS.derrota;
    } else if (q.ganhou) {
      const r = await env.DB.prepare('INSERT INTO calcada_robo (dia, aparelho, n) VALUES (?, ?, 1) ON CONFLICT (dia, aparelho) DO UPDATE SET n = n + 1 RETURNING n')
        .bind(dia, q.id).first();
      if (((r && r.n) || 1) <= ROBO_POR_DIA) delta = PTS.robo;
    }
    for (const per of pers) {
      await env.DB.prepare(`INSERT INTO calcada (periodo, aparelho, nome, av, nv, pontos, ganhas, jogadas, ganhas_gente, jogadas_gente, atualizado)
          VALUES (?, ?, ?, ?, ?, MAX(0, ?), ?, 1, ?, ?, ?)
          ON CONFLICT (periodo, aparelho) DO UPDATE SET nome = excluded.nome, av = excluded.av, nv = excluded.nv, pontos = MAX(0, pontos + ?),
          ganhas = ganhas + excluded.ganhas, jogadas = jogadas + 1, ganhas_gente = ganhas_gente + excluded.ganhas_gente,
          jogadas_gente = jogadas_gente + excluded.jogadas_gente, atualizado = CASE WHEN ? != 0 THEN excluded.atualizado ELSE atualizado END`)
        .bind(per, q.id, nome, av, nv, delta, q.ganhou ? 1 : 0, gente && q.ganhou ? 1 : 0, gente ? 1 : 0, agora, delta, delta).run();
    }
    try { await somarCopa(env, Object.assign({}, q, { nome, nv }), delta, gente, agora); } catch (e) {}   // 10/11: no fim de semana da Copa
  }
}
const FILTRO = 'NOT EXISTS (SELECT 1 FROM ranking_fora f WHERE f.aparelho = r.aparelho) AND NOT EXISTS (SELECT 1 FROM bloqueios b WHERE b.aparelho = r.aparelho)';
// a lista do período em ordem (já sem quem pediu para sair, bloqueados e apelidos genéricos)
export async function ordenados(env, per) {
  const sql = usaPontos(env, per)
    ? `SELECT aparelho, nome, av, nv, pontos, ganhas, jogadas, atualizado FROM calcada r WHERE periodo = ? AND pontos > 0 AND ${FILTRO}
        ORDER BY pontos DESC, (ganhas * 1.0 / jogadas) DESC, atualizado ASC LIMIT ${LER}`
    : `SELECT aparelho, nome, av, nv, ganhas, jogadas, atualizado FROM ranking r WHERE periodo = ? AND ganhas > 0 AND ${FILTRO}
        ORDER BY ganhas DESC, jogadas ASC, atualizado ASC LIMIT ${LER}`;
  const { results } = await env.DB.prepare(sql).bind(per).all();
  return (results || []).filter(x => !nomeGenerico(x.nome) && !nomeOfensivo(x.nome));   // 3.38.2: apelido ofensivo também fica de fora
}
export async function lista(env, per, fim, eu, reiAp) {
  const pts = usaPontos(env, per), todos = await ordenados(env, per);
  const soc = await socios(env, todos.slice(0, TOP).map(x => x.aparelho));   // 03/11: a ★ de sócio aparece no ranking
  let fts = new Map(); try { fts = await fotosDe(env, todos.slice(0, TOP).map(x => x.aparelho)); } catch (e) {}   // 10/11: a foto do sócio no lugar do avatar
  const ks = new Map(); for (const x of todos.slice(0, TOP)) { try { ks.set(x.aparelho, await chaveHall(x.aparelho)); } catch (e) {} }   // 23/12: a chave de cada um (para o Cartão do jogador)
  const top = todos.slice(0, TOP).map((x, i) => Object.assign({ pos: i + 1, nome: x.nome, av: x.av, nv: x.nv, ganhas: x.ganhas, jogadas: x.jogadas },
    pts ? { pontos: x.pontos } : {}, { eu: !!eu && x.aparelho === eu, rei: !!reiAp && x.aparelho === reiAp, socio: soc.has(x.aparelho), foto: fts.get(x.aparelho) || null, k: ks.get(x.aparelho) || null }));
  let meu = null;
  // 08/12 (dono, P2): a sua posição também quando você está entre os 20 (antes só aparecia fora deles)
  const iTop = top.findIndex(x => x.eu);
  if (eu && iTop >= 0) { const x = todos[iTop]; meu = Object.assign({ pos: iTop + 1, ganhas: x.ganhas, jogadas: x.jogadas }, pts ? { pontos: x.pontos } : {}); }
  else if (eu) {
    const me = await env.DB.prepare(`SELECT nome, ${pts ? 'pontos, ' : ''}ganhas, jogadas, atualizado FROM ${pts ? 'calcada' : 'ranking'} WHERE periodo = ? AND aparelho = ?`)
      .bind(per, eu).first();
    if (me) {
      const base = Object.assign({ ganhas: me.ganhas, jogadas: me.jogadas }, pts ? { pontos: me.pontos } : {});
      const tem = pts ? me.pontos > 0 : me.ganhas > 0, i = todos.findIndex(x => x.aparelho === eu);
      if (nomeGenerico(me.nome) || nomeOfensivo(me.nome)) meu = Object.assign({ pos: null, oculto: 'nome' }, base);
      else if (i >= 0) meu = Object.assign({ pos: i + 1 }, base);
      else if (tem) {
        const c = pts
          ? await env.DB.prepare(`SELECT COUNT(*) AS n FROM calcada r WHERE periodo = ? AND pontos > 0 AND ${FILTRO}
              AND (pontos > ? OR (pontos = ? AND ganhas * ? > ? * jogadas) OR (pontos = ? AND ganhas * ? = ? * jogadas AND atualizado < ?))`)
            .bind(per, me.pontos, me.pontos, me.jogadas, me.ganhas, me.pontos, me.jogadas, me.ganhas, me.atualizado).first()
          : await env.DB.prepare(`SELECT COUNT(*) AS n FROM ranking r WHERE periodo = ? AND ganhas > 0 AND ${FILTRO}
              AND (ganhas > ? OR (ganhas = ? AND (jogadas < ? OR (jogadas = ? AND atualizado < ?))))`)
            .bind(per, me.ganhas, me.ganhas, me.jogadas, me.jogadas, me.atualizado).first();
        meu = Object.assign({ pos: ((c && c.n) || 0) + 1 }, base);
      } else meu = Object.assign({ pos: null }, base, pts ? {} : { ganhas: 0 });
    }
  }
  // 08/12 (dono, P2: "faltam 6 para o 40º"): quanto falta para passar quem está logo acima (só o número; o nome não vai)
  if (meu && meu.pos > 1) {
    let a = todos[meu.pos - 2] || null;
    if (!a && meu.pos - 2 >= todos.length) {
      try {
        a = pts
          ? await env.DB.prepare(`SELECT pontos, ganhas FROM calcada r WHERE periodo = ? AND pontos > 0 AND ${FILTRO} ORDER BY pontos DESC, (ganhas * 1.0 / jogadas) DESC, atualizado ASC LIMIT 1 OFFSET ?`).bind(per, meu.pos - 2).first()
          : await env.DB.prepare(`SELECT ganhas FROM ranking r WHERE periodo = ? AND ganhas > 0 AND ${FILTRO} ORDER BY ganhas DESC, jogadas ASC, atualizado ASC LIMIT 1 OFFSET ?`).bind(per, meu.pos - 2).first();
      } catch (e) {}
    }
    if (a) meu.acima = { pos: meu.pos - 1, faltam: Math.max(0, pts ? (a.pontos || 0) - (meu.pontos || 0) : (a.ganhas || 0) - (meu.ganhas || 0)) };
  }
  return { top, eu: meu, fim, pontos: pts, total: todos.length };
}
// Rei da Calçada: o 1º da semana passada (guardado 10 min para a mesa não perguntar ao banco toda hora)
// 03/11 (regras do dono): depois do começo dos limites, a coroa é só de sócio: o Rei é o sócio mais bem colocado da
// semana passada. Quem não é sócio continua pontuando; se ficou em 1º, o app avisa que seria o Rei (quase).
const REI = { sem: null, em: 0, dados: null, quase: null };
async function socios(env, aparelhos) {
  const tem = new Set();
  for (let i = 0; i < aparelhos.length; i += 90) {
    const parte = aparelhos.slice(i, i + 90);
    try {
      const { results } = await env.DB.prepare(`SELECT aparelho FROM planos WHERE ate > ? AND aparelho IN (${parte.map(() => '?').join(',')})`).bind(Date.now(), ...parte).all();
      (results || []).forEach(r => tem.add(r.aparelho));
    } catch (e) {}
  }
  return tem;
}
export async function reiDaSemana(env) {
  const agora = agoraDe(env), sem = periodos(agora - 7 * DIA).sem;
  if (!env.RANKING_AGORA && REI.sem === sem && agora - REI.em < 10 * 60000) return REI.dados;
  const lista = await ordenados(env, sem);
  let x = lista[0] || null, quase = null;
  if (x && limitesValem(env, inicio(sem) + 7 * DIA - 1)) {   // semanas que terminam depois do começo dos limites (a de 2/11 em diante)
    const s = await socios(env, lista.map(y => y.aparelho));
    if (!s.has(x.aparelho)) { quase = x.aparelho; x = lista.find(y => s.has(y.aparelho)) || null; }
  }
  REI.sem = sem; REI.em = agora; REI.quase = quase; REI.dados = x ? { aparelho: x.aparelho, nome: x.nome, av: x.av, nv: x.nv } : null;
  return REI.dados;
}
// 13/11 (pedido do dono): Campeão do Mês. O sócio mais bem colocado do ranking do mês passado fica com a pedra Dourada
// durante o mês seguinte inteiro: só ele usa, e na mesa online as pedras que ele joga caem douradas na tela de todo mundo
// (com o selo 🥇 ao lado do nome). Quem não é sócio e ficou em 1º sabe que seria o campeão (quase), como na coroa do Rei.
// A primeira é a de novembro de 2026 (vale em dezembro); antes disso, ninguém.
const CAMP = { mes: null, em: 0, dados: null, quase: null };
export const CAMPEAO_DESDE = 'M2026-11';
export async function campeaoDoMes(env) {
  const agora = agoraDe(env), mes = periodos(inicio(periodos(agora).mes) - DIA).mes;   // o mês passado
  if (mes < CAMPEAO_DESDE) return null;
  if (!env.RANKING_AGORA && CAMP.mes === mes && agora - CAMP.em < 10 * 60000) return CAMP.dados;
  const lista = await ordenados(env, mes);
  let x = lista[0] || null, quase = null;
  if (x) {
    const s = await socios(env, lista.map(y => y.aparelho));
    if (!s.has(x.aparelho)) { quase = x.aparelho; x = lista.find(y => s.has(y.aparelho)) || null; }
  }
  CAMP.mes = mes; CAMP.em = agora; CAMP.quase = quase; CAMP.dados = x ? { aparelho: x.aparelho, nome: x.nome, av: x.av, nv: x.nv, mes } : null;
  return CAMP.dados;
}
// 24/11 (dono: "bastante destaque para os campeões"): o Rei de uma semana e o Campeão de um mês quaisquer (já acabados),
// com a mesma regra da coroa e da Dourada, para o Hall da Fama (campeoes.js guarda cada um quando aparece)
export const inicioPeriodo = inicio;
export async function reiDe(env, sem) {
  const lista = await ordenados(env, sem); let x = lista[0] || null;
  if (x && limitesValem(env, inicio(sem) + 7 * DIA - 1)) { const s = await socios(env, lista.map(y => y.aparelho)); if (!s.has(x.aparelho)) x = lista.find(y => s.has(y.aparelho)) || null; }
  return x ? { aparelho: x.aparelho, nome: x.nome, av: x.av, nv: x.nv, pontos: x.pontos || x.ganhas || 0 } : null;
}
export async function campeaoMesDe(env, mes) {
  if (mes < CAMPEAO_DESDE) return null;
  const lista = await ordenados(env, mes); let x = lista[0] || null;
  if (x) { const s = await socios(env, lista.map(y => y.aparelho)); if (!s.has(x.aparelho)) x = lista.find(y => s.has(y.aparelho)) || null; }
  return x ? { aparelho: x.aparelho, nome: x.nome, av: x.av, nv: x.nv, pontos: x.pontos || x.ganhas || 0 } : null;
}
// GET /ranking/campeao?aparelho= -> { campeao: { nome, mes, eu } | null, quase } (o app confere ao abrir, para liberar a Dourada)
export async function campeaoRota(req, env, origin, h, url) {
  const ap = idOk(url.searchParams.get('aparelho')) ? url.searchParams.get('aparelho') : null;
  let c = null; try { c = await campeaoDoMes(env); } catch (e) {}
  return h.json({ campeao: c ? { nome: c.nome, mes: c.mes, eu: !!ap && ap === c.aparelho } : null, quase: !!ap && CAMP.quase === ap }, 200, origin);
}
// GET /ranking?aparelho= -> { semana, mes, fora, rei, regras, completo }
// Planos (28/10): sem plano, depois do lançamento, o ranking mostra só o Rei da Calçada e os 3 primeiros da semana; a
// lista completa da semana e do mês e a sua posição são dos sócios (completo = false: o app mostra o convite).
export const TOP_GRATIS = 3;
export async function ranking(req, env, origin, h, url) {
  const ap = idOk(url.searchParams.get('aparelho')) ? url.searchParams.get('aparelho') : null;
  const p = periodos(agoraDe(env));
  const fora = ap ? !!(await env.DB.prepare('SELECT 1 AS x FROM ranking_fora WHERE aparelho = ?').bind(ap).first()) : false;
  let rei = null; try { rei = await reiDaSemana(env); } catch (e) {}
  const eu = fora ? null : ap, reiAp = rei && rei.aparelho;
  const completo = !limitesValem(env) || (!!ap && await temPlano(env, ap));
  let reiFoto = null; if (rei) { try { reiFoto = (await fotosDe(env, [rei.aparelho])).get(rei.aparelho) || null; } catch (e) {} }
  let reiF = false; if (rei) { try { const r = await env.DB.prepare('SELECT sx FROM perfil_sexo WHERE aparelho = ?').bind(rei.aparelho).first(); reiF = !!r && r.sx === 'f'; } catch (e) {} }   // 16/12: Rainha
  let camp = null; try { camp = await campeaoDoMes(env); } catch (e) {}   // 13/11: Campeão do Mês
  let campFoto = null; if (camp) { try { campFoto = (await fotosDe(env, [camp.aparelho])).get(camp.aparelho) || null; } catch (e) {} }
  const semana = await lista(env, p.sem, p.fimSem, eu, reiAp);
  // 08/12 (dono, P2): sem plano, a sua posição (semana e mês) e quantos lugares do top 20 estão escondidos; os nomes e os
  // pontos além dos 3 primeiros não saem do servidor (o app desenha as linhas borradas)
  const mesL = await lista(env, p.mes, p.fimMes, eu, reiAp);
  const mes = completo ? mesL : { top: [], eu: mesL.eu, fim: p.fimMes, pontos: mesL.pontos, trancado: true, borrado: Math.min(TOP, mesL.top.length) };
  // 31/12: o ranking do ano, com a mesma regra do mês (a lista é dos sócios; a sua posição, de todo mundo)
  let ano; if (p.ano >= ANO_DESDE) { const l = await lista(env, p.ano, p.fimAno, eu, reiAp); ano = completo ? l : { top: [], eu: l.eu, fim: p.fimAno, pontos: l.pontos, trancado: true, borrado: Math.min(TOP, l.top.length) }; ano.ano = Number(p.ano.slice(1)); }
  if (!completo) { semana.borrado = Math.max(0, Math.min(TOP, semana.top.length) - TOP_GRATIS); semana.top = semana.top.slice(0, TOP_GRATIS); semana.trancado = true; }
  return h.json({ semana, mes, ano, fora, completo, topGratis: TOP_GRATIS,
    rei: rei ? { nome: rei.nome, av: rei.av, nv: rei.nv, foto: reiFoto, eu: !!ap && ap === reiAp, f: reiF || undefined } : null, quaseRei: !!ap && REI.quase === ap,
    campeao: camp ? { nome: camp.nome, av: camp.av, nv: camp.nv, foto: campFoto, mes: camp.mes, eu: !!ap && ap === camp.aparelho } : null, quaseCampeao: !!ap && CAMP.quase === ap,
    regras: { pontosDesde: pontosDesde(env), ...PTS, roboPorDia: ROBO_POR_DIA, parPorDia: PAR_POR_DIA } }, 200, origin);
}
// GET /ranking/mais?aparelho=…&qual=semana|mes&de=20 — 15/12 (dono: "mostrar o ranking completo após o 20º com botão ver mais"):
// do 21º em diante, de 30 em 30 (até o 300º), para quem vê o ranking completo
const MAIS = 30;
export async function mais(req, env, origin, h, url) {
  const ap = idOk(url.searchParams.get('aparelho')) ? url.searchParams.get('aparelho') : null;
  const q = url.searchParams.get('qual'), qual = q === 'mes' || q === 'ano' ? q : 'semana';
  const de = Math.max(TOP, Math.min(LER, parseInt(url.searchParams.get('de'), 10) || TOP));
  const completo = !limitesValem(env) || (!!ap && await temPlano(env, ap));
  if (!completo) return h.json({ erro: 'socio' }, 403, origin);
  const p = periodos(agoraDe(env)), per = qual === 'ano' ? p.ano : qual === 'mes' ? p.mes : p.sem;
  const fora = ap ? !!(await env.DB.prepare('SELECT 1 AS x FROM ranking_fora WHERE aparelho = ?').bind(ap).first()) : false;
  const eu = fora ? null : ap;
  let reiAp = null; try { const rei = await reiDaSemana(env); reiAp = rei && rei.aparelho; } catch (e) {}
  const pts = usaPontos(env, per), todos = await ordenados(env, per), fatia = todos.slice(de, de + MAIS), ids = fatia.map(x => x.aparelho);
  const soc = await socios(env, ids);
  let fts = new Map(); try { fts = await fotosDe(env, ids); } catch (e) {}
  const ks = new Map(); for (const a of ids) { try { ks.set(a, await chaveHall(a)); } catch (e) {} }
  const itens = fatia.map((x, i) => Object.assign({ pos: de + i + 1, nome: x.nome, av: x.av, nv: x.nv, ganhas: x.ganhas, jogadas: x.jogadas },
    pts ? { pontos: x.pontos } : {}, { eu: !!eu && x.aparelho === eu, rei: !!reiAp && x.aparelho === reiAp, socio: soc.has(x.aparelho), foto: fts.get(x.aparelho) || null, k: ks.get(x.aparelho) || null }));
  return h.json({ itens, fim: de + MAIS >= todos.length }, 200, origin);
}
// POST /ranking/fora {aparelho, fora: true|false} — não aparecer (ou voltar a aparecer) no ranking
export async function sairDoRanking(req, env, origin, h) {
  let b; try { b = JSON.parse(await req.text()); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  if (!b || !idOk(b.aparelho)) return h.json({ erro: 'aparelho' }, 400, origin);
  if (b.fora) await env.DB.prepare('INSERT INTO ranking_fora (aparelho, em) VALUES (?, ?) ON CONFLICT (aparelho) DO NOTHING').bind(b.aparelho, Date.now()).run();
  else await env.DB.prepare('DELETE FROM ranking_fora WHERE aparelho = ?').bind(b.aparelho).run();
  REI.em = 0; CAMP.em = 0;   // quem saiu (ou voltou) pode mudar quem é o Rei (e o Campeão do Mês)
  return h.json({ ok: true, fora: !!b.fora }, 200, origin);
}
// 31/12 (dono: "alguma coisa para os vencedores de 2026"): quem mais pontuou no ano. O ranking por pontos conta em meses desde novembro: vale a
// soma de novembro e dezembro. Como nos outros títulos, vale para sócio. Só leitura, guardada por 5 minutos
const A26 = { em: 0, dados: null };
export const FIM_2026 = Date.parse('2027-01-01T00:00:00-04:00'), FESTA_2026 = Date.parse('2027-01-02T00:00:00-04:00');
export async function ano2026(env, agora) {
  if (A26.dados && agora >= A26.em && agora - A26.em < 5 * 60000 && (A26.em >= FIM_2026) === (agora >= FIM_2026)) return A26.dados;
  const { results } = await env.DB.prepare(`SELECT aparelho, SUM(pontos) AS pontos, SUM(ganhas) AS ganhas, SUM(jogadas) AS jogadas, MAX(atualizado) AS atualizado FROM calcada r
      WHERE periodo IN ('M2026-11', 'M2026-12') AND pontos > 0 AND ${FILTRO} GROUP BY aparelho ORDER BY pontos DESC, (SUM(ganhas) * 1.0 / SUM(jogadas)) DESC, atualizado ASC LIMIT 40`).all();
  const l = results || [], s = await socios(env, l.map(x => x.aparelho)), top = [];
  for (const x of l) {
    if (top.length >= 3) break; if (!s.has(x.aparelho)) continue;
    const u = await env.DB.prepare("SELECT nome, av FROM calcada WHERE aparelho = ? AND periodo IN ('M2026-11', 'M2026-12') ORDER BY atualizado DESC LIMIT 1").bind(x.aparelho).first();
    if (u && !nomeGenerico(u.nome) && !nomeOfensivo(u.nome)) top.push({ ap: x.aparelho, nome: u.nome, av: u.av, pontos: x.pontos });
  }
  const z = (await ordenados(env, 'M2026-12')).slice(0, 40), sz = await socios(env, z.map(x => x.aparelho)), d = z.find(x => sz.has(x.aparelho)) || null;
  A26.em = agora; A26.dados = { top, dez: d ? { ap: d.aparelho, nome: d.nome, av: d.av, pontos: d.pontos } : null };
  return A26.dados;
}
// No agendado: o ranking guarda no máximo 13 meses; as contas do dia (robôs e pares), 2 dias
export async function limparRanking(env) {
  await env.DB.prepare('DELETE FROM ranking WHERE atualizado < ?').bind(Date.now() - 400 * DIA).run();
  await env.DB.prepare('DELETE FROM calcada WHERE atualizado < ?').bind(Date.now() - 400 * DIA).run();
  const velho = diaManaus(Date.now() - 2 * DIA);
  await env.DB.prepare('DELETE FROM calcada_robo WHERE dia < ?').bind(velho).run();
  await env.DB.prepare('DELETE FROM calcada_par WHERE dia < ?').bind(velho).run();
}
// 17/11 (pedido do dono): avatar (ou foto aprovada) e a ★ de sócio nos placares das noites de evento (Sexta e Segunda).
// O avatar é o da última partida contada no ranking; quem não tem fica com a inicial do apelido (no app).
export async function perfis(env, aparelhos) {
  const ids = [...new Set((aparelhos || []).filter(Boolean))].slice(0, 30), out = new Map(); if (!ids.length) return out;
  const soc = await socios(env, ids); let fts = new Map(); try { fts = await fotosDe(env, ids); } catch (e) {}
  const avs = new Map();
  try {
    const { results } = await env.DB.prepare(`SELECT aparelho, av FROM calcada WHERE av IS NOT NULL AND aparelho IN (${ids.map(() => '?').join(',')}) ORDER BY atualizado`).bind(...ids).all();
    (results || []).forEach(r => avs.set(r.aparelho, r.av));
  } catch (e) {}
  for (const a of ids) out.set(a, { av: avs.get(a) || null, socio: soc.has(a), foto: fts.get(a) || null });
  return out;
}
