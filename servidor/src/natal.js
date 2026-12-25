// 21/12 (pedido do dono): presente de fim de ano, só de 24/12 00:00 a 25/12 23:59 (Manaus).
//  - quem está sem plano e já usava o app antes do dia 24 ganha 7 dias de sócio ao abrir o app;
//  - pessoa nova também ganha os mesmos 7 dias ao abrir (24/12, dono: "mesmo não sendo através de convites"); com convite, fica
//    anotado quem convidou;
//  - sócio pagante não recebe o presente: vira Embaixador e convida sem limite;
//  - quem ganhou o presente também convida, sem limite (21/12, dono: "os convites são ilimitados");
//  - passe de 7 ou 15 dias valendo: os 7 dias entram no fim do passe (e a pessoa também é Embaixadora);
//  - menor de 18, bloqueado e presente do administrador ficam de fora; a cortesia (os donos) é Embaixadora, sem ganhar dias.
// O presente vale até o fim do dia (23:59:59) para ninguém ser cortado no meio da partida, usa o mesmo plano de quem paga (o
// jogo inteiro já sabe tratar) e fica anotado em natal_presente: enquanto planos.ate for igual ao "ate" de lá, o tempo é do
// presente. Ele não conta como sócio pagante, não ganha número de carteira e tem avisos próprios.
const DIA = 86400000, MANAUS = 4 * 3600000;
export const NATAL_INI = Date.UTC(2026, 11, 24, 4), NATAL_FIM = Date.UTC(2026, 11, 26, 4);
export const NATAL_DIAS = 7;
const PASSES = ['aps', 'apq'], PAUSA = 'natal26-pausa';
const idOk = v => /^[a-z0-9-]{8,40}$/i.test(String(v || ''));
const limpa = (v, max) => String(v == null ? '' : v).replace(/[\u0000-\u001F\u007F]/g, '').replace(/\s+/g, ' ').trim().slice(0, max);
const relogio = env => Number(env && env.COPA_AGORA) || Date.now();   // COPA_AGORA: só nos testes
const LETRAS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const novoConvite = () => [...crypto.getRandomValues(new Uint8Array(6))].map(b => LETRAS[b % LETRAS.length]).join('');
export const conviteOk = v => { const c = String(v || '').toUpperCase().replace(/[^A-Z0-9]/g, ''); return /^[A-HJ-NP-Z2-9]{6}$/.test(c) ? c : null; };
export const naJanela = agora => agora >= NATAL_INI && agora < NATAL_FIM;
// fim do 7º dia depois de hoje: 24/12 vale até 31/12 às 23:59:59; 25/12, até 01/01 às 23:59:59
export const fimDoPresente = agora => { const d = new Date(agora - MANAUS); return Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate() + NATAL_DIAS + 1) + MANAUS - 1; };
const um = async (env, sql, ...v) => { try { return await env.DB.prepare(sql).bind(...v).first(); } catch (e) { return null; } };
const todos = async (env, sql, ...v) => { try { const { results } = await env.DB.prepare(sql).bind(...v).all(); return results || []; } catch (e) { return []; } };
export const pausado = async env => !!(await um(env, 'SELECT 1 AS x FROM marcos WHERE chave = ?', PAUSA));

// SQL: o tempo de agora do plano "p" é do presente (e não do que a pessoa pagou). No passe com os 7 dias somados, só depois
// que o passe acaba.
export const PRESENTE_SQL = (p, agora) => `EXISTS (SELECT 1 FROM natal_presente np WHERE np.aparelho = ${p}.aparelho AND np.ate = ${p}.ate AND COALESCE(np.ate_antes, 0) <= ${Math.floor(agora)})`;
export async function presenteDe(env, aparelho) {
  return await um(env, 'SELECT aparelho, via, padrinho, padrinho_nome, ate_antes, ate, em FROM natal_presente WHERE aparelho = ?', aparelho);
}

async function conviteDe(env, aparelho, nome, tipo, agora) {
  for (let k = 0; k < 5; k++) {
    const c = await um(env, 'SELECT codigo, tipo FROM natal_convite WHERE aparelho = ?', aparelho);
    if (c) {
      if (c.tipo !== tipo && tipo === 'socio') await env.DB.prepare('UPDATE natal_convite SET tipo = ? WHERE aparelho = ?').bind(tipo, aparelho).run();   // ganhou o presente e depois assinou
      return c.codigo;
    }
    try { await env.DB.prepare('INSERT OR IGNORE INTO natal_convite (codigo, aparelho, nome, tipo, em) VALUES (?, ?, ?, ?, ?)').bind(novoConvite(), aparelho, limpa(nome, 16) || null, tipo, agora).run(); } catch (e) {}
  }
  return null;
}
const usados = async (env, aparelho) => ((await um(env, "SELECT COUNT(*) AS n FROM natal_presente WHERE padrinho = ? AND via = 'convite'", aparelho)) || {}).n || 0;
// o que o app mostra para convidar: o código e quantos já entraram por ele
async function meuConvite(env, aparelho, nome, tipo, agora) {
  const codigo = await conviteDe(env, aparelho, nome, tipo, agora), n = await usados(env, aparelho);
  return codigo ? { codigo, tipo, usados: n } : null;
}
// já usava o app antes do dia 24? Vale também pelo apelido: o iPhone apaga os dados do navegador depois de uns dias sem abrir, e a
// pessoa volta com um código novo
async function jaUsava(env, aparelho, nome) {
  const j = await um(env, 'SELECT primeiro FROM jogadores WHERE aparelho = ?', aparelho);
  if (j && j.primeiro < NATAL_INI) return true;
  const n = limpa(nome, 16).toLowerCase(); if (n.length < 2) return false;
  return !!(await um(env, 'SELECT 1 AS x FROM jogadores_nome n JOIN jogadores j ON j.aparelho = n.aparelho WHERE lower(n.nome) = ? AND j.primeiro < ? AND n.aparelho <> ? LIMIT 1', n, NATAL_INI, aparelho));
}
// grava o presente e o plano juntos (ou nenhum dos dois). Uma vez por aparelho.
async function dar(env, aparelho, via, padrinho, plano, ate, agora, novoCodigo) {
  const st = [env.DB.prepare('INSERT INTO natal_presente (aparelho, via, padrinho, padrinho_nome, ate_antes, ate, em) VALUES (?, ?, ?, ?, ?, ?, ?)')
    .bind(aparelho, via, padrinho ? padrinho.aparelho : null, padrinho ? padrinho.nome : null, plano && plano.ate ? plano.ate : null, ate, agora)];
  if (plano) st.push(env.DB.prepare('UPDATE planos SET ate = ? WHERE aparelho = ?').bind(ate, aparelho));
  else st.push(env.DB.prepare('INSERT INTO planos (aparelho, ate, desde, codigo) VALUES (?, ?, ?, ?)').bind(aparelho, ate, agora, novoCodigo()));
  try { await env.DB.batch(st); return true; } catch (e) { return false; }
}

// POST /natal {aparelho, nome, menor, convite?}: o app chama ao abrir. Devolve o que a pessoa vê:
//  { presente: {ate, via, de, desde, novo}, convite: {codigo, tipo, usados}, embaixador, passe, pedeConvite, fora }
// (conta e novoCodigo vêm de pagamentos.js)
export async function natal(req, env, origin, h, { conta, novoCodigo }) {
  let b; try { b = await req.json(); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  if (!b || !idOk(b.aparelho)) return h.json({ erro: 'aparelho' }, 400, origin);
  const agora = relogio(env), ap = b.aparelho, nome = limpa(b.nome, 16);
  const g = await presenteDe(env, ap), aberto = naJanela(agora) && !(await pausado(env));
  const pres = (x, novo) => ({ ate: x.ate, via: x.via, de: x.padrinho_nome || null, desde: x.em, novo: !!novo });
  const fecha = async r => h.json(Object.assign({ aberto, fim: NATAL_FIM }, r), 200, origin);
  if (!aberto) return fecha(g ? { presente: pres(g) } : { fora: 'fechado' });
  const menor = !!b.menor || !!(await um(env, 'SELECT 1 AS x FROM jogadores_nome WHERE aparelho = ? AND menor = 1', ap));
  if (menor) return fecha({ fora: 'menor' });
  if (await um(env, 'SELECT 1 AS x FROM bloqueios WHERE aparelho = ?', ap)) return fecha({ fora: 'bloqueado' });
  const p = await um(env, 'SELECT ate, codigo FROM planos WHERE aparelho = ?', ap), valendo = !!(p && p.ate > agora);
  const pago = await um(env, "SELECT produto FROM pedidos WHERE aparelho = ? AND status = 'pago' ORDER BY pago_em DESC LIMIT 1", ap);
  if (g) {   // já ganhou: quem assinou depois, ou tem passe, convida como sócio
    const socio = g.via === 'passe' || (valendo && p.ate !== g.ate && !!pago);
    return fecha({ presente: pres(g), embaixador: socio, passe: g.via === 'passe', convite: await meuConvite(env, ap, nome, socio ? 'socio' : 'presente', agora) });
  }
  if (valendo) {
    if (!pago) {   // presente do administrador: já tem tudo, sem nenhuma das duas telas. 23/12: a cortesia (os donos) convida como Embaixador
      if (!(await um(env, 'SELECT 1 AS x FROM cortesias WHERE aparelho = ?', ap))) return fecha({ fora: 'cortesia' });
      return fecha({ embaixador: true, passe: false, convite: await meuConvite(env, ap, nome, 'socio', agora) });
    }
    let passe = null;
    const renova = await um(env, "SELECT 1 AS x FROM assinaturas WHERE aparelho = ? AND status = 'ativa'", ap);
    if (PASSES.includes(pago.produto) && !renova) {
      const ate = p.ate + NATAL_DIAS * DIA;
      if (await dar(env, ap, 'passe', null, p, ate, agora, novoCodigo)) passe = { ate, via: 'passe', padrinho_nome: null, em: agora };
    }
    return fecha(Object.assign({ embaixador: true, passe: !!passe, convite: await meuConvite(env, ap, nome, 'socio', agora) }, passe ? { presente: pres(passe, true), conta: await conta(env, ap) } : {}));
  }
  // sem plano
  let via = 'casa', padrinho = null;
  if (!(await jaUsava(env, ap, nome))) {
    const cod = conviteOk(b.convite);
    padrinho = cod ? await um(env, 'SELECT aparelho, nome, tipo FROM natal_convite WHERE codigo = ?', cod) : null;
    if (padrinho && padrinho.aparelho !== ap) via = 'convite'; else { via = 'novo'; padrinho = null; }   // 24/12: sem convite também ganha
  }
  const ate = fimDoPresente(agora);
  if (!(await dar(env, ap, via, padrinho, p, ate, agora, novoCodigo))) {   // dois toques ao mesmo tempo: o primeiro valeu
    const ja = await presenteDe(env, ap);
    if (!ja) return h.json({ erro: 'tente' }, 503, origin);
    return fecha({ presente: pres(ja), conta: await conta(env, ap), convite: await meuConvite(env, ap, nome, 'presente', agora) });
  }
  return fecha({ presente: pres({ ate, via, padrinho_nome: padrinho && padrinho.nome, em: agora }, true), conta: await conta(env, ap), convite: await meuConvite(env, ap, nome, 'presente', agora) });
}

// ---- trocar de aparelho (pagamentos.js, levarPlano): dois presentes não somam, e o presente não aumenta um plano pago ----
// Devolve o "até" que vale depois da troca, ou null quando nenhum dos dois tem presente (a regra de sempre).
export async function ateNaTroca(env, de, para, agora) {
  const gd = await presenteDe(env, de.aparelho), gp = await presenteDe(env, para.aparelho);
  if (!gd && !gp) return null;
  const sobra = x => Math.max(0, (x || 0) - agora), eDe = !!gd && gd.via !== 'passe' && gd.ate === de.ate, ePara = !!gp && gp.via !== 'passe' && gp.ate === para.ate;
  if (!eDe && !ePara) return null;   // os dois pagos (um deles pagou por cima do presente): soma como sempre
  if (eDe && ePara) return Math.max(de.ate, para.ate);
  // um é presente e o outro é pago: se a compra veio depois do presente, soma (a pessoa pagou por cima); se veio antes, fica o maior
  const g = eDe ? gd : gp, pagoAp = eDe ? para.aparelho : de.aparelho;
  const c = await um(env, "SELECT MAX(pago_em) AS em FROM pedidos WHERE aparelho = ? AND status = 'pago'", pagoAp);
  return c && c.em > g.em ? agora + sobra(de.ate) + sobra(para.ate) : Math.max(de.ate, para.ate);
}
// o registro do presente vai com a pessoa (de e para = { aparelho, ate } de antes da troca). Com presente nos dois, fica um só
export async function levarPresente(env, de, para) {
  const run = async (sql, ...v) => { try { await env.DB.prepare(sql).bind(...v).run(); } catch (e) {} };
  const gd = await presenteDe(env, de.aparelho), gp = await presenteDe(env, para.aparelho);
  if (gd || gp) {
    const g = gd && gp ? (gd.ate >= gp.ate ? gd : gp) : gd || gp, outro = g === gd ? para : de, outroPres = g === gd ? gp : gd;
    const antes = Math.max(g.ate_antes || 0, outroPres ? 0 : outro.ate || 0) || null;   // o que era pago conta como pago até acabar
    await run('DELETE FROM natal_presente WHERE aparelho IN (?, ?)', de.aparelho, para.aparelho);
    await run('INSERT OR IGNORE INTO natal_presente (aparelho, via, padrinho, padrinho_nome, ate_antes, ate, em) VALUES (?, ?, ?, ?, ?, ?, ?)', para.aparelho, g.via, g.padrinho, g.padrinho_nome, antes, g.ate, g.em);
  }
  await run('UPDATE natal_presente SET padrinho = ? WHERE padrinho = ?', para.aparelho, de.aparelho);
  if (await um(env, 'SELECT 1 AS x FROM natal_convite WHERE aparelho = ?', de.aparelho)) {   // o código que já foi mandado para os amigos continua valendo
    await run('DELETE FROM natal_convite WHERE aparelho = ?', para.aparelho);
    await run('UPDATE natal_convite SET aparelho = ? WHERE aparelho = ?', para.aparelho, de.aparelho);
  }
}

// ---- avisos no celular (só maiores de 18 têm avisos). Só o do último dia (convida) vai para a caixa de notificações, que é igual para todos ----
const hm = t => { const d = new Date(t - MANAUS); return { dia: d.toISOString().slice(0, 10), h: d.getUTCHours() }; };
export const AVISOS_NATAL = {
  presente: { titulo: 'Seu presente de Natal chegou', texto: 'Você ganhou 7 dias de Sócio da Calçada, com tudo liberado. Abra o app até amanhã para começar a valer.', url: '/?abrir=natal' },
  ultima: { titulo: 'Seu presente de Natal ainda está aqui', texto: 'São 7 dias de Sócio da Calçada, com tudo liberado. Abra o jogo até 25/12, às 23h59, para ganhar e convidar amigos e familiares.', url: '/?abrir=natal' },
  // 25/12 (dono): o último dia de convidar. ev=natal: no sino, não aparece para menor de 18; "até 25/12" faz o sino tirar depois do dia
  convida: { titulo: 'O presente de Natal termina hoje', texto: 'Dê 7 dias de Sócio da Calçada aos amigos e familiares que ainda não jogam. Convide quantos quiser, até 25/12, às 23h59.', url: '/?abrir=natal&ev=natal' },
  embaixador: { titulo: 'Você é Embaixador da Calçada', texto: 'Neste Natal, o presente passa pela sua mão: dê 7 dias de sócio para quem você quiser chamar para a mesa, até amanhã.', url: '/?abrir=natal' },
  vespera: { titulo: 'Seu presente vale até amanhã', texto: 'Amanhã é o último dia dos seus 7 dias de sócio. Aproveite a mesa sem limite.', url: '/' },
  fim: { titulo: 'Seus 7 dias de presente acabaram', texto: 'Gostou de jogar sem limite? Escolha seu plano e continue sócio.', url: '/?abrir=natal' }
};
export async function avisosNatal(env, agora) {
  const t = hm(agora), out = []; if (t.dia < '2026-12-24' || t.dia > '2027-01-20') return out;
  const parado = await pausado(env);
  if (!parado && t.dia === '2026-12-24' && t.h >= 9 && t.h <= 11) out.push({ chave: 'natal26:presente', para: 'natalSemPlano', msg: AVISOS_NATAL.presente }, { chave: 'natal26:embaixador', para: 'natalSocios', msg: AVISOS_NATAL.embaixador });
  // 25/12 (dono): das 14h às 19h, um aviso só para cada pessoa: quem ainda não abriu o presente, e quem já pode convidar (este vai também no sino, para todos)
  if (!parado && t.dia === '2026-12-25' && t.h >= 14 && t.h <= 19) out.push({ chave: 'natal26:ultima', para: 'natalSemPlano', msg: AVISOS_NATAL.ultima }, { chave: 'natal26:convida', para: 'natalConvida', caixa: true, msg: AVISOS_NATAL.convida });
  // véspera (quem acaba amanhã) e o dia seguinte ao fim, de manhã; cada pessoa recebe uma vez de cada
  if (t.h >= 9 && t.h <= 11) {
    const hoje = Date.parse(t.dia + 'T00:00:00-04:00');
    out.push({ chave: 'natal26:vespera', para: 'natalPresente', de: hoje + DIA, ate: hoje + 2 * DIA, msg: AVISOS_NATAL.vespera });
    out.push({ chave: 'natal26:fim', para: 'natalPresente', de: hoje - DIA, ate: hoje, msg: AVISOS_NATAL.fim });
  }
  return out;
}
// quem recebe cada um (usado por avisosDeEvento, em index.js): [sql, valores]
export function publicoNatal(ev, naoFoi, agora, sobra) {
  const base = 'SELECT DISTINCT a.id, a.endpoint, a.p256dh, a.auth FROM avisos a JOIN avisos_id i ON i.endpoint = a.endpoint';
  const fora = `i.aparelho NOT IN (SELECT aparelho FROM bloqueios) AND i.aparelho NOT IN (SELECT aparelho FROM jogadores_nome WHERE menor = 1)`;
  if (ev.para === 'natalSemPlano') return [`${base} JOIN jogadores j ON j.aparelho = i.aparelho WHERE j.primeiro < ${NATAL_FIM} AND ${naoFoi} AND ${fora}
      AND NOT EXISTS (SELECT 1 FROM avisos_id i2 JOIN planos p ON p.aparelho = i2.aparelho WHERE i2.endpoint = a.endpoint AND p.ate > ?)
      AND NOT EXISTS (SELECT 1 FROM natal_presente n WHERE n.aparelho = i.aparelho) ORDER BY a.id LIMIT ?`, [ev.chave, agora, sobra]];
  if (ev.para === 'natalSocios') return [`${base} JOIN planos p ON p.aparelho = i.aparelho WHERE p.ate > ? AND ${naoFoi} AND ${fora}
      AND (EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago') OR EXISTS (SELECT 1 FROM cortesias c WHERE c.aparelho = p.aparelho)) AND NOT ${PRESENTE_SQL('p', agora)} ORDER BY a.id LIMIT ?`, [agora, ev.chave, sobra]];
  if (ev.para === 'natalConvida') return [`${base} WHERE ${naoFoi} AND ${fora} AND NOT EXISTS (SELECT 1 FROM avisos_ev u WHERE u.aviso = a.id AND u.chave = 'natal26:ultima')
      AND (EXISTS (SELECT 1 FROM natal_convite v WHERE v.aparelho = i.aparelho) OR EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = i.aparelho AND p.ate > ? AND (EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago') OR EXISTS (SELECT 1 FROM cortesias c WHERE c.aparelho = p.aparelho)))) ORDER BY a.id LIMIT ?`, [ev.chave, agora, sobra]];
  if (ev.para === 'natalPresente') return [`${base} JOIN planos p ON p.aparelho = i.aparelho JOIN natal_presente n ON n.aparelho = p.aparelho AND n.ate = p.ate
      WHERE n.ate >= ? AND n.ate < ? AND ${naoFoi} AND ${fora} ORDER BY a.id LIMIT ?`, [ev.de, ev.ate, ev.chave, sobra]];
  return null;
}

// ---- área do administrador ----
// GET /dono/natal: os números do presente (só totais, mais os Embaixadores que mais trouxeram gente)
export async function donoNatal(req, env, origin, h) {
  if (!(await h.ehDono(req, env))) return h.json({ erro: 'nao-autorizado' }, 401, origin);
  const agora = relogio(env);
  const t = await um(env, `SELECT COUNT(*) AS total, SUM(n.via = 'casa') AS casa, SUM(n.via = 'convite') AS convite, SUM(n.via = 'passe') AS passe, SUM(n.via = 'novo') AS novo,
      SUM(EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = n.aparelho AND p.ate = n.ate AND p.ate > ?1)) AS valendo,
      SUM(EXISTS (SELECT 1 FROM presenca s WHERE s.aparelho = n.aparelho AND s.visto_em > ?2)) AS online,
      SUM(n.via <> 'passe' AND EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = n.aparelho AND d.status = 'pago' AND d.pago_em > n.em)) AS assinaram FROM natal_presente n`, agora, Date.now() - 120000) || {};
  const top = await todos(env, `SELECT COALESCE(c.nome, 'Sem apelido') AS nome, c.tipo, COUNT(*) AS n FROM natal_presente n JOIN natal_convite c ON c.aparelho = n.padrinho WHERE n.via = 'convite' GROUP BY c.aparelho ORDER BY n DESC, MIN(n.em) LIMIT 10`);
  const emb = await um(env, "SELECT SUM(tipo = 'socio') AS socios, SUM(tipo = 'presente') AS presenteados FROM natal_convite") || {};
  return h.json({ agora, ini: NATAL_INI, fim: NATAL_FIM, aberto: naJanela(agora), pausado: await pausado(env), total: t.total || 0, casa: t.casa || 0, convite: t.convite || 0, passe: t.passe || 0, novo: t.novo || 0,
    valendo: t.valendo || 0, online: t.online || 0, assinaram: t.assinaram || 0, embaixadores: emb.socios || 0, presenteados: emb.presenteados || 0, top }, 200, origin);
}
// POST /dono/natal/pausar {pausar}: para (ou volta) a entrega de presentes e convites. Quem já ganhou continua com os 7 dias.
export async function donoNatalPausar(req, env, origin, h) {
  if (!(await h.ehDono(req, env))) return h.json({ erro: 'nao-autorizado' }, 401, origin);
  let b; try { b = await req.json(); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  if (b && b.pausar) await env.DB.prepare('INSERT OR IGNORE INTO marcos (chave, em) VALUES (?, ?)').bind(PAUSA, Date.now()).run();
  else await env.DB.prepare('DELETE FROM marcos WHERE chave = ?').bind(PAUSA).run();
  return h.json({ ok: true, pausado: await pausado(env) }, 200, origin);
}
