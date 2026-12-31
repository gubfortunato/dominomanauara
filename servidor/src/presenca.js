// "No app agora" (3.26): enquanto o app está aberto e na tela, ele avisa a cada minuto (e quando troca de tela) em que
// parte do jogo a pessoa está — início, partida offline, mesa online, sala de espera... O administrador vê a lista.
// Guarda o código aleatório do aparelho, o apelido, o avatar, o nível e a tela, por no máximo 1 dia. Menor de 18 entra
// só na contagem (sem apelido nem avatar).
import { apelidoBarrado, pegaPeloApelido } from './bloqueio.js';
import { anotarAcesso, quando } from './numeros.js';
import { novidades } from './rede.js';   // 23/12: pedido de amizade, recado ou chamado esperando
const idOk = v => /^[a-z0-9-]{8,40}$/i.test(String(v || ''));
const limpa = (v, max) => String(v == null ? '' : v).replace(/[\u0000-\u001F\u007F]/g, '').replace(/\s+/g, ' ').trim().slice(0, max);
// 27/10 (limite de escritas do plano grátis): o app avisa a cada 20 s, mas o banco só é escrito quando algo muda
// (tela, modo, detalhe, apelido...) ou a cada 85 s; a lista "no app agora" passa a olhar os últimos 120 s.
const REPETE_MS = 85000, JANELA_MS = 120000, ULT = new Map();
export const JANELA_PRESENCA = JANELA_MS;
const TELAS = ['who', 'home', 'setup', 'game', 'sala', 'profile', 'apoio', 'estilo', 'fale', 'anuncie', 'patro', 'instalar', 'dono', 'calcada', 'mais'];

// 3.26.2: em tempo real — o app avisa a cada 20 s e na hora em que troca de tela; ao sair do app (ou fechar), avisa
// que saiu ({saiu: true}, mandado como texto pelo sendBeacon) e some da lista na hora.
// POST /presenca {aparelho, nome, av, nv, tela, modo, detalhe, menor} ou {aparelho, saiu: true}
export async function avisar(req, env, origin, h) {
  let b; try { b = JSON.parse(await req.text()); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  if (!b || !idOk(b.aparelho)) return h.json({ erro: 'aparelho' }, 400, origin);
  if (b.saiu) { ULT.delete(b.aparelho); try { await env.DB.prepare('UPDATE presenca SET visto_em = 0 WHERE aparelho = ?').bind(b.aparelho).run(); } catch (e) {} return h.json({ ok: true }, 200, origin); }
  const menor = !!b.menor;
  const tela = TELAS.includes(b.tela) ? b.tela : 'home';
  const modo = ['off', 'on'].includes(b.modo) ? b.modo : null;
  const vals = [b.aparelho, menor ? null : limpa(b.nome, 16) || null, menor ? null : (/^[a-z0-9_-]{1,16}$/i.test(String(b.av || '')) ? String(b.av) : null),
      Math.max(1, Math.min(50, Math.floor(Number(b.nv) || 1))), tela, modo, menor ? null : limpa(b.detalhe, 60) || null, menor ? 1 : 0, Date.now()];
  const chave = JSON.stringify(vals.slice(0, -1)), u = ULT.get(b.aparelho), agora = Date.now();
  await anotarAcesso(env, b, agora, JANELA_MS);   // 03/11: números do administrador (acessos por hora, partidas, pico)
  // 3.41: o administrador pediu outro apelido: o app mostra o aviso e leva para a troca (com o app aberto, em até 1 minuto).
  // Vem antes do 'aviso repetido' (que não grava de novo), para não pular o aviso.
  const barrado = !menor && b.nome && await apelidoBarrado(env, b.aparelho, limpa(b.nome, 16));
  if (!menor && b.nome) { try { await pegaPeloApelido(env, b.aparelho, limpa(b.nome, 16)); } catch (e) {} }   // 11/11: voltou com outro aparelho
  let rede; if (!menor && b.nome) { try { const r = await novidades(env, b.aparelho); if (r.n || r.pq) rede = r; } catch (e) {} }   // 23/12
  if (u && u.k === chave && agora - u.t < REPETE_MS) return h.json(Object.assign({ ok: true }, barrado ? { apelido: 'trocar' } : {}, rede ? { rede } : {}), 200, origin);
  if (ULT.size > 3000) ULT.clear();
  try {
    await env.DB.prepare(`INSERT INTO presenca (aparelho, nome, av, nv, tela, modo, detalhe, menor, visto_em) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT (aparelho) DO UPDATE SET nome = excluded.nome, av = excluded.av, nv = excluded.nv, tela = excluded.tela, modo = excluded.modo,
        detalhe = excluded.detalhe, menor = excluded.menor, visto_em = excluded.visto_em`)
      .bind(...vals).run();
    ULT.set(b.aparelho, { k: chave, t: agora });
  } catch (e) {}   // banco sem escrita (limite do dia): o jogo segue; a lista do administrador fica sem esta pessoa
  return h.json(Object.assign({ ok: true }, barrado ? { apelido: 'trocar' } : {}, rede ? { rede } : {}), 200, origin);
}
// GET /dono/presenca -> quem está com o app aberto agora (avisou nos últimos 50 s e não saiu)
let DIA24 = null;
export async function donoPresenca(req, env, origin, h) {
  if (!(await h.ehDono(req, env))) return h.json({ erro: 'nao-autorizado' }, 401, origin);
  const { results } = await env.DB.prepare(`SELECT p.aparelho, p.nome, p.av, p.nv, p.tela, p.modo, p.detalhe, p.menor, p.visto_em,
      (SELECT 1 FROM bloqueios b WHERE b.aparelho = p.aparelho) AS bloq,
      (SELECT 1 FROM apelidos_trocar t WHERE t.aparelho = p.aparelho) AS trocar,
      (SELECT 1 FROM planos s WHERE s.aparelho = p.aparelho AND s.ate > ?) AS socio,
      -- 21/12 (dono: "saber identificar cada usuário desse plano presente em tempo real"): até quando vale, quem deu e se já assinou
      n.ate AS natal_ate, n.via AS natal_via, n.padrinho_nome AS natal_de, (n.ate IS NOT NULL AND n.ate = (SELECT ate FROM planos s2 WHERE s2.aparelho = p.aparelho)) AS natal_vale
    FROM presenca p LEFT JOIN natal_presente n ON n.aparelho = p.aparelho WHERE p.visto_em > ? AND p.aparelho NOT LIKE 'teste-publicacao-%' ORDER BY p.visto_em DESC LIMIT 120`).bind(Date.now(), Date.now() - JANELA_MS).all();   // 18/11: e quem é sócio (a estrela na lista do dono)
  const lista = results || [];
  // 3.26.1: quem está na entrada sem cadastro (sem apelido) entra só na contagem, como os menores
  // 3.30: quantos abriram o app nas últimas 24 h (a presença guarda 1 dia; só a contagem, sem nomes)
  // 09/12 (conferência do dono: o painel mostrava 83 pessoas em 24 h e eram 411): quem sai do app fica com visto_em = 0 na
  // presença e sumia da conta. As 24 h vêm agora dos acessos por hora (as últimas 24 horas de Manaus), guardadas por 1 minuto.
  let dia = DIA24 && Date.now() - DIA24.t < 60000 ? DIA24.r : null;
  if (!dia) {
    const a = quando(Date.now()), ontem = quando(Date.now() - 86400000).dia;
    dia = await env.DB.prepare(`SELECT COUNT(DISTINCT a.aparelho) AS n, COUNT(DISTINCT CASE WHEN n.menor = 1 THEN a.aparelho END) AS menores
      FROM acessos_hora a LEFT JOIN jogadores_nome n ON n.aparelho = a.aparelho WHERE (a.dia = ? OR (a.dia = ? AND a.hora > ?)) AND a.aparelho NOT LIKE 'teste-%'`)
      .bind(a.dia, ontem, a.hora).first();
    DIA24 = { t: Date.now(), r: dia };
  }
  return h.json({ agora: lista.filter(x => !x.menor && x.nome), menores: lista.filter(x => x.menor).length,
    semCadastro: lista.filter(x => !x.menor && !x.nome).length, agoraServidor: Date.now(),
    dia: { n: (dia && dia.n) || 0, menores: (dia && dia.menores) || 0 } }, 200, origin);
}
// No agendado: some quem não aparece há mais de 1 dia
export async function limparPresenca(env) {
  await env.DB.prepare('DELETE FROM presenca WHERE visto_em < ?').bind(Date.now() - 86400000).run();
}
