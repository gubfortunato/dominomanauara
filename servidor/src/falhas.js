// 25/12 (a mesa rápida ficou 10 horas falhando em 24/12 e ninguém ficou sabendo): toda falha do servidor é contada por hora e por
// pedido (só o caminho e a mensagem do erro, sem dados de jogador). Repetiu na mesma hora: aviso no aparelho do dono, uma vez a cada 3 horas por pedido.
import { avisarDono } from './pessoa.js';
const NOMES = [[/^\/mesa\/rapida/, 'Mesa rápida', 3], [/^\/mesa\/nova/, 'Mesa com os amigos', 3], [/^\/mesa\//, 'Entrar na mesa online', 5], [/^\/(pagar|asaas|pedido)/, 'Pagamento', 2], [/^\/plano/, 'Plano de sócio', 5], [/^\/natal/, 'Presente de Natal', 5], [/^\/rede/, 'Amigos', 8], [/^\/ranking/, 'Ranking', 8]];
export const rotaDe = p => String(p || '').replace(/[\w-]*\d[\w-]*/g, x => x.length > 9 ? 'K' : x).replace(/\d{4,}/g, 'N').slice(0, 60);
export async function anotarFalha(env, caminho, erro, agora = Date.now()) {
  const msg = String(erro || '').slice(0, 200); if (/long-running import/i.test(msg)) return;   // o banco se atualizando numa publicação (segundos)
  const rota = rotaDe(caminho), hora = new Date(agora - 4 * 3600000).toISOString().slice(0, 13);
  const r = await env.DB.prepare('INSERT INTO falhas (hora, rota, n, erro) VALUES (?, ?, 1, ?) ON CONFLICT (hora, rota) DO UPDATE SET n = n + 1, erro = excluded.erro RETURNING n').bind(hora, rota, msg).first();
  const [, nome, lim] = NOMES.find(x => x[0].test(rota)) || [null, rota, 8]; if (!r || r.n < lim || r.n > lim + 2) return;
  await avisarDono(env, `falha:${rota}:${Math.floor(agora / (3 * 3600000))}`, `Problema no jogo: ${nome}`, `${r.n} pedidos falharam nesta hora. Mande um print deste aviso para o Claude.`, '/?abrir=dono');
}
export async function limparFalhas(env) { try { await env.DB.prepare('DELETE FROM falhas WHERE hora < ?').bind(new Date(Date.now() - 30 * 86400000).toISOString().slice(0, 13)).run(); } catch (e) {} }
