// Confere a mesa online publicada: cria uma mesa, entra pelo WebSocket, lê a resposta e sai (a mesa some).
const url = process.argv[2];
// 28/10 (planos): um aparelho novo a cada teste (quem não é Apoiador cria 1 mesa por dia); o painel esconde 'teste-publicacao-*'
const id = 'teste-publicacao-' + Date.now().toString(36);
// 3.41: só cria mesa quem está com o app aberto: o teste avisa que está no app antes (e que saiu, no fim)
const H = { 'content-type': 'application/json', origin: 'https://dominomanauara.com.br' };
await fetch(url + '/presenca', { method: 'POST', headers: H, body: JSON.stringify({ aparelho: id, nome: 'Teste', av: 'a1', tela: 'home' }) }).catch(() => {});
const saiu = () => fetch(url + '/presenca', { method: 'POST', headers: H, body: JSON.stringify({ aparelho: id, saiu: true }) }).catch(() => {});
// 25/12: o pedido da mesa rápida (em 24/12 ele falhou por 10 horas e a publicação não percebeu)
let rr, jr; for (let k = 0; k < 6; k++) { rr = await fetch(url + '/mesa/rapida', { method: 'POST', headers: H, body: JSON.stringify({ id, nome: 'Teste', av: 'a1', nv: 1, agora: 1 }) }).catch(() => null); jr = rr ? await rr.json().catch(() => ({})) : {}; if (jr.teste) break; await new Promise(r => setTimeout(r, 5000)); }
const rapida = rr && rr.status === 200 && jr.teste ? 'mesa rápida ok' : 'MESA RAPIDA FALHOU ' + (rr && rr.status) + ' ' + JSON.stringify(jr);
const r = await fetch(url + '/mesa/nova', { method: 'POST', headers: { 'content-type': 'application/json', origin: 'https://dominomanauara.com.br' },
  body: JSON.stringify({ id, nome: 'Teste', av: 'a1' }) });
const j = await r.json().catch(() => ({}));
if (r.status !== 201) { console.log(rapida + ' | criar mesa: código ' + r.status + ' ' + JSON.stringify(j)); await saiu(); process.exit(0); }
const resumo = await new Promise(res => {
  const ws = new WebSocket(url.replace(/^http/, 'ws') + '/mesa/' + j.codigo + '/ws', { headers: { origin: H.origin } });   // 3.41: a mesa só aceita a conexão vinda do app
  const t = setTimeout(() => res('sem resposta em 10 s'), 10000);
  ws.onopen = () => ws.send(JSON.stringify({ t: 'entrar', id, nome: 'Teste', av: 'a1' }));
  ws.onmessage = e => {
    clearTimeout(t);
    try { const m = JSON.parse(e.data); res(`fase ${m.fase}, cadeira ${m.minha}, ${m.cad.filter(Boolean).length} sentado`); ws.send(JSON.stringify({ t: 'sair' })); }
    catch (x) { res('resposta estranha: ' + String(e.data).slice(0, 80)); }
    setTimeout(() => { try { ws.close(); } catch (x) {} }, 400);
  };
  ws.onerror = () => { clearTimeout(t); res('erro no WebSocket'); };
});
console.log(`${rapida} | mesa ${j.codigo}: ${resumo}`);
await saiu();
setTimeout(() => process.exit(0), 600);
