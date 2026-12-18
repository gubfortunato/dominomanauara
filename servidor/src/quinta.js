// 08/12 (pedido do dono, com as regras de referência que ele mandou): QUINTA DAS DUPLAS — toda quinta, das 20h às 23h (Manaus).
// - Só entra quem está em dupla (a sala da dupla, pelo cartão da Quinta no início). Dupla desafia dupla.
// - Cada disputa é melhor de 3 partidas de 100 pontos, com as regras de sempre (30 s por jogada; passou, a turma joga por você).
// - Quem ganha fica na mesa até perder; quem perde volta para o fim da fila (a dupla junta). As mesmas 4 pessoas só se
//   enfrentam de novo depois de 2 minutos: quem chegar na fila nesse tempo desafia primeiro; se ninguém aparecer, vale a revanche.
// - Sem robôs: a disputa só começa com as 4 pessoas na mesa. Sair da partida, ou cair e não voltar em 60 s, é W.O.: a dupla
//   perde a disputa e quem saiu não volta para a fila; para o parceiro, a disputa não conta (nem vitória nem derrota).
// - Quem não é sócio joga livre na Quinta (não gasta as partidas grátis do dia). Só maiores de 18 (como a dupla na mesa rápida).
// - As mesas abrem conforme a fila (até 14). Às 23h a fila fecha, as disputas em andamento terminam e sai a classificação.
// - Placar da Quinta: disputas vencidas e a maior sequência de vitórias; recomeça a cada quinta. Nada mexe no ranking geral.
// A fila é um objeto só (a Mesa de nome "quinta"); cada mesa da Quinta é uma Mesa com m.quinta (mesa.js).
const MANAUS = 4 * 3600000, DIA = 86400000;
export const QUINTA = { inicio: 20, fim: 23, alvo: 100, vence: 2, mesas: 14, revanche: 120000, chegar: 60000, largou: 60000, entrePartidas: 20000, fimDisputa: 15000, comecar: 2500 };
export function quintaAgora(t) { const d = new Date((t || Date.now()) - MANAUS), h = d.getUTCHours(); return d.getUTCDay() === 4 && h >= QUINTA.inicio && h < QUINTA.fim; }
// QUINTA_TESTE = '1' liga a Quinta agora (só no teste local); COPA_AGORA muda a hora (testes)
export const quintaValendo = env => (env && env.QUINTA_TESTE === '1') || quintaAgora(Number(env && env.COPA_AGORA) || Date.now());
// a semana do placar: o dia da última quinta (Manaus); de sexta a quarta, o placar mostrado é o da quinta que passou
export function semanaQuinta(t) {
  const d = new Date((t || Date.now()) - MANAUS), volta = (d.getUTCDay() - 4 + 7) % 7;
  return new Date(d.getTime() - volta * DIA).toISOString().slice(0, 10);
}
const idOk = v => /^[a-z0-9-]{8,40}$/i.test(String(v || ''));
export const chaveDupla = ids => ids.slice().sort().join('|');
const encontro = (a, b) => [a, b].sort().join('#');
const pp = c => ({ id: c.id, nome: c.nome, av: c.av || null, nv: c.nv || 1, bairro: c.bairro || null });
async function estado(o) { const q = (await o.ctx.storage.get('qq')) || {}; q.fila = q.fila || []; q.mesas = q.mesas || {}; q.onde = q.onde || {}; q.encontros = q.encontros || {}; return q; }
const mesaDO = (o, cod) => o.env.MESA.get(o.env.MESA.idFromName(cod));
// um pedido de cada vez (como a fila da mesa rápida)
export function quintaVez(o, fn) { const vez = (o.qVez || Promise.resolve()).then(fn); o.qVez = vez.catch(() => {}); return vez; }

// 17/12 (dono: "se a dupla quiser jogar logo e não tiver parceiros, dar a opção de jogar com a turma do bairro contra eles"): a dupla
// sozinha na fila pode jogar na mesa rápida, os dois juntos, enquanto espera. Enquanto ela está jogando (o celular avisa a cada
// consulta), a fila não a chama: quando a partida acaba, ela vai para a disputa da Quinta.
const TURMA_JOGANDO = 15000, TURMA_SALA = 180000;
const ocupada = (d, agora) => !!d.jogando && agora - d.jogando < TURMA_JOGANDO;
function statusDe(q, id) {
  const c = q.onde[id]; if (c) return { codigo: c.codigo };
  const i = q.fila.findIndex(d => d.ids.includes(id));
  if (i >= 0) {
    const d = q.fila[i], t = d.turma && Date.now() - d.turma.t < TURMA_SALA ? d.turma : null;
    return { pos: i + 1, duplas: q.fila.length, mesas: Object.keys(q.mesas).length, turma: t && t.por !== id ? t.codigo : undefined, minhaTurma: t && t.por === id ? t.codigo : undefined };
  }
  return { fora: true, mesas: Object.keys(q.mesas).length };
}
function limpar(q, agora) {
  for (const k of Object.keys(q.encontros)) if (agora - q.encontros[k] > QUINTA.revanche) delete q.encontros[k];
  for (const id of Object.keys(q.onde)) if (agora - q.onde[id].t > 3 * 3600000) delete q.onde[id];
  for (const c of Object.keys(q.mesas)) if (agora - (q.mesas[c].visto || q.mesas[c].desde || 0) > 3 * 3600000) delete q.mesas[c];
}
// junta as duplas: primeiro as mesas com donos esperando desafiantes (a 1ª dupla da fila desafia), depois mesas novas com
// as duas primeiras duplas da fila. A revanche (as mesmas 4) espera 2 minutos; o alarme confere de novo.
async function casar(o, q) {
  const agora = Date.now();
  if (!quintaValendo(o.env)) { q.fila = []; return; }   // 23h: a fila fecha
  const bloq = (a, b) => (q.encontros[encontro(a, b)] || 0) > agora - QUINTA.revanche;
  for (const [cod, me] of Object.entries(q.mesas)) {
    if (!me.livre || !me.reis) continue;
    const i = q.fila.findIndex(d => !bloq(d.k, me.reis) && !ocupada(d, agora));   // 17/12: quem está jogando com a turma termina a partida
    if (i < 0) continue;
    const d = q.fila[i];
    let r = null; try { r = await mesaDO(o, cod).fetch('https://mesa/quinta/desafiantes', { method: 'POST', body: JSON.stringify({ pess: d.pess }) }); } catch (e) {}
    if (r && r.status === 200) { q.fila.splice(i, 1); me.livre = false; me.visto = agora; for (const id of d.ids) q.onde[id] = { codigo: cod, t: agora }; }
    else if (r && r.status === 410) delete q.mesas[cod];
  }
  while (q.fila.length >= 2 && Object.keys(q.mesas).length < QUINTA.mesas) {
    let par = null;
    for (let i = 0; i < q.fila.length && !par; i++) for (let j = i + 1; j < q.fila.length && !par; j++) if (!bloq(q.fila[i].k, q.fila[j].k) && !ocupada(q.fila[i], agora) && !ocupada(q.fila[j], agora)) par = [i, j];
    if (!par) break;
    const a = q.fila[par[0]], b = q.fila[par[1]];
    let ok = null;
    for (let t = 0; t < 6 && !ok; t++) {
      const cod = String(10000 + Math.floor(Math.random() * 90000));
      let r = null; try { r = await mesaDO(o, cod).fetch('https://mesa/quinta/abrir', { method: 'POST', body: JSON.stringify({ codigo: cod, duplas: [a.pess, b.pess] }) }); } catch (e) {}
      if (r && r.status === 201) ok = cod;
    }
    if (!ok) break;
    q.fila.splice(par[1], 1); q.fila.splice(par[0], 1);
    q.mesas[ok] = { reis: null, livre: false, desde: agora, visto: agora };
    for (const id of a.ids.concat(b.ids)) q.onde[id] = { codigo: ok, t: agora };
  }
  if (q.fila.length) { try { await o.ctx.storage.setAlarm(agora + 10000); } catch (e) {} }
}
export async function quintaAlarme(o) {
  return quintaVez(o, async () => { const q = await estado(o); limpar(q, Date.now()); await casar(o, q); await o.ctx.storage.put('qq', q); });
}
// a dupla entra na fila (pela sala da dupla: quem criou e o parceiro)
export async function quintaEntrar(o, b) {
  return quintaVez(o, async () => {
    const pess = (Array.isArray(b && b.pess) ? b.pess : []).map(x => o.pessoa(x)).filter(Boolean);
    if (pess.length !== 2 || pess[0].id === pess[1].id || pess.some(x => x.menor)) return { erro: 'dados' };
    if (!quintaValendo(o.env)) return { erro: 'fechada' };
    const q = await estado(o), agora = Date.now(), k = chaveDupla(pess.map(x => x.id));
    limpar(q, agora);
    for (const x of pess) { const c = q.onde[x.id]; if (c && q.mesas[c.codigo]) return { codigo: c.codigo }; }
    for (const x of pess) delete q.onde[x.id];
    if (!q.fila.some(d => d.k === k)) {
      q.fila = q.fila.filter(d => !d.ids.some(i => pess.some(x => x.id === i)));   // quem já estava em outra dupla na fila sai dela
      q.fila.push({ k, ids: pess.map(x => x.id), pess: pess.map(pp), desde: agora });
    }
    await casar(o, q); await o.ctx.storage.put('qq', q);
    return statusDe(q, pess[0].id);
  });
}
export async function quintaStatus(o, id, jogando) {
  if (jogando && idOk(id)) {   // 17/12: a dupla está jogando com a turma: a fila espera a partida acabar
    await quintaVez(o, async () => { const q = await estado(o), d = q.fila.find(x => x.ids.includes(id)); if (d) { d.jogando = Date.now(); await o.ctx.storage.put('qq', q); } });
  }
  const q = await estado(o);
  return Object.assign(idOk(id) ? statusDe(q, id) : { fora: true }, { aberta: quintaValendo(o.env) });
}
// 17/12: a dupla sozinha na fila vai jogar com a turma: guarda a sala da dupla para o parceiro entrar (o primeiro que tocou vale)
export async function quintaTurma(o, b) {
  return quintaVez(o, async () => {
    const id = String((b && b.id) || ''), sala = String((b && b.sala) || '');
    if (!idOk(id) || !/^\d{5}$/.test(sala)) return { erro: 'dados' };
    if (!quintaValendo(o.env)) return { erro: 'fechada' };
    const q = await estado(o), agora = Date.now(), d = q.fila.find(x => x.ids.includes(id));
    if (!d) return { erro: 'fila' };
    if (d.turma && agora - d.turma.t < TURMA_SALA) return { codigo: d.turma.codigo };
    // 17/12 (dono: "não conseguimos nem ter a opção de jogar com a turma do bairro"): vale para quem está esperando na fila,
    // sozinho ou não (se desse para casar com outra dupla, a fila já teria chamado)
    d.turma = { codigo: sala, por: id, t: agora }; d.jogando = agora;
    await o.ctx.storage.put('qq', q);
    return { codigo: sala };
  });
}
export async function quintaSair(o, id) {
  return quintaVez(o, async () => { const q = await estado(o); q.fila = q.fila.filter(d => !d.ids.includes(String(id || ''))); await o.ctx.storage.put('qq', q); return { ok: true }; });
}
// o fim de uma disputa (a mesa avisa): o placar, a dupla que perdeu volta para o fim da fila e a mesa espera os próximos
// semDisputa: a outra dupla não chegou (ninguém jogou): os que estavam ficam como donos da mesa, sem mexer no placar
export async function quintaResultado(o, b) {
  return quintaVez(o, async () => {
    const q = await estado(o), agora = Date.now(), cod = String((b && b.codigo) || '');
    const venc = (b.venc || []).map(x => o.pessoa(x)).filter(Boolean), perd = (b.perd || []).map(x => o.pessoa(x)).filter(Boolean);
    const kv = venc.length === 2 ? chaveDupla(venc.map(x => x.id)) : null, kp = perd.length === 2 ? chaveDupla(perd.map(x => x.id)) : null;
    if (kv && kp) q.encontros[encontro(kv, kp)] = agora;
    if (!b.semDisputa) { try { await placarAnotar(o.env, venc, perd, b.wo || null, Number(b.seq) || 1); } catch (e) {} }
    for (const x of perd) delete q.onde[x.id];
    for (const id of Array.isArray(b.sairam) ? b.sairam : []) if (q.onde[id] && q.onde[id].codigo === cod) delete q.onde[id];   // não chegaram a tempo
    const aberta = quintaValendo(o.env);
    if (kp && !b.wo && !b.semDisputa && aberta && !q.fila.some(d => d.k === kp)) q.fila.push({ k: kp, ids: perd.map(x => x.id), pess: perd.map(pp), desde: agora });
    if (kv && aberta && !b.fechar) { q.mesas[cod] = Object.assign(q.mesas[cod] || { desde: agora }, { reis: kv, livre: true, visto: agora }); for (const x of venc) q.onde[x.id] = { codigo: cod, t: agora }; }
    else { delete q.mesas[cod]; for (const x of venc) if (q.onde[x.id] && q.onde[x.id].codigo === cod) delete q.onde[x.id]; }
    await casar(o, q); await o.ctx.storage.put('qq', q);
    return { ok: true };
  });
}
// a mesa acabou (ninguém ficou): tira da conta da fila
export async function quintaFechou(o, b) {
  return quintaVez(o, async () => {
    const q = await estado(o), cod = String((b && b.codigo) || '');
    delete q.mesas[cod];
    for (const id of Object.keys(q.onde)) if (q.onde[id].codigo === cod) delete q.onde[id];
    await casar(o, q); await o.ctx.storage.put('qq', q);
    return { ok: true };
  });
}
// ---- Placar da Quinta ----
async function placarAnotar(env, venc, perd, woId, seq) {
  const sem = semanaQuinta();
  for (const x of venc) {
    await env.DB.prepare(`INSERT INTO quinta_placar (semana, aparelho, nome, av, vitorias, seq, maxseq, disputas) VALUES (?, ?, ?, ?, 1, ?, ?, 1)
      ON CONFLICT (semana, aparelho) DO UPDATE SET nome = excluded.nome, av = excluded.av, vitorias = vitorias + 1, seq = excluded.seq, maxseq = MAX(maxseq, excluded.seq), disputas = disputas + 1`)
      .bind(sem, x.id, x.nome, x.av || null, seq, seq).run();
  }
  // quem perdeu: a sequência zera. No W.O., para o parceiro de quem saiu, a disputa não conta
  for (const x of perd) {
    if (woId && x.id !== woId) continue;
    await env.DB.prepare(`INSERT INTO quinta_placar (semana, aparelho, nome, av, vitorias, seq, maxseq, disputas) VALUES (?, ?, ?, ?, 0, 0, 0, 1)
      ON CONFLICT (semana, aparelho) DO UPDATE SET nome = excluded.nome, av = excluded.av, seq = 0, disputas = disputas + 1`)
      .bind(sem, x.id, x.nome, x.av || null).run();
  }
}
export async function quintaPlacar(env, id) {
  const sem = semanaQuinta(), hoje = new Date(Date.now() - MANAUS).toISOString().slice(0, 10);
  let lista = [], eu = null;
  try {
    const r = await env.DB.prepare('SELECT aparelho, nome, av, vitorias, maxseq, seq FROM quinta_placar WHERE semana = ? AND vitorias > 0 ORDER BY vitorias DESC, maxseq DESC, nome LIMIT 15').bind(sem).all();
    lista = (r.results || []).map((x, i) => ({ pos: i + 1, nome: x.nome, av: x.av, vitorias: x.vitorias, maxseq: x.maxseq, eu: !!id && x.aparelho === id }));
    if (idOk(id)) {
      const m = await env.DB.prepare('SELECT vitorias, maxseq, seq, disputas FROM quinta_placar WHERE semana = ? AND aparelho = ?').bind(sem, id).first();
      if (m) eu = { vitorias: m.vitorias, maxseq: m.maxseq, seq: m.seq, disputas: m.disputas };
    }
  } catch (e) {}
  return { semana: sem, hoje: sem === hoje, aoVivo: quintaValendo(env), lista, eu };
}
