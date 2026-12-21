// 08/12 (dono: "uma única definição de sócio pagante ativo, e todos os painéis lendo da mesma fonte"). Sócio pagante
// ativo = a pessoa (o código de sócio, que vale para todos os aparelhos dela) com plano valendo agora, sem cortesia, sem
// presente do administrador que ela não pagou, sem os aparelhos de teste e os do administrador. Pagamentos, Acompanhamento,
// Relatório do dia, Crescimento e a lista "Sócios da Calçada" leem daqui.
// 21/12: e sem o tempo do presente de fim de ano (quem já foi sócio e ganhou o presente não volta a contar como pagante)
import { PRESENTE_SQL } from './natal.js';
export const socioSQL = agora => `FROM planos p WHERE p.ate > ? AND p.aparelho NOT LIKE 'teste-%'
  AND p.aparelho NOT IN (SELECT aparelho FROM cortesias) AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)
  AND NOT EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho = p.aparelho AND g.ate = p.ate AND g.tirado IS NULL
    AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = g.aparelho AND d.status = 'pago'))
  AND NOT ${PRESENTE_SQL('p', agora)}`;
export async function contarSocios(env, agora) {
  agora = agora || Date.now();
  try {
    const r = await env.DB.prepare(`SELECT COUNT(DISTINCT p.codigo) AS pessoas, COUNT(*) AS aparelhos ${socioSQL(agora)}`).bind(agora).first();
    return { pessoas: (r && r.pessoas) || 0, aparelhos: (r && r.aparelhos) || 0 };
  } catch (e) { return { pessoas: 0, aparelhos: 0, falhou: true }; }
}
// quantos aparelhos já pagaram alguma vez (sem teste e sem os do administrador)
export async function jaPagaram(env) {
  try {
    const r = await env.DB.prepare(`SELECT COUNT(DISTINCT aparelho) AS n FROM pedidos WHERE status = 'pago' AND aparelho IS NOT NULL AND aparelho <> ''
      AND aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)`).first();
    return (r && r.n) || 0;
  } catch (e) { return 0; }
}
