// Guia Expresso: o site é estático (pasta dist). Este Worker só responde /api/*;
// todo o resto é servido direto dos arquivos.
// /api/cotacoes: cotações PTAX do Banco Central (API Olinda, pública e gratuita), guardadas 30 min.

const MOEDAS = ["USD", "EUR", "GBP", "CAD", "AUD", "CHF", "JPY", "DKK", "NOK", "SEK"];
const OLINDA = "https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/";
const CACHE_SEG = 1800;

function dataBcb(d) {
  // formato MM-DD-AAAA, no fuso de Brasília
  const p = new Intl.DateTimeFormat("en-US", { timeZone: "America/Sao_Paulo", year: "numeric", month: "2-digit", day: "2-digit" })
    .formatToParts(d).reduce((o, x) => ((o[x.type] = x.value), o), {});
  return `${p.month}-${p.day}-${p.year}`;
}

async function ptax(moeda, inicio, fim) {
  const url = `${OLINDA}CotacaoMoedaPeriodo(moeda=@moeda,dataInicial=@dataInicial,dataFinalCotacao=@dataFinalCotacao)` +
    `?@moeda='${moeda}'&@dataInicial='${inicio}'&@dataFinalCotacao='${fim}'&$format=json&$top=100`;
  const r = await fetch(url, { headers: { accept: "application/json" }, cf: { cacheTtl: CACHE_SEG } });
  if (!r.ok) throw new Error("BCB " + r.status + " " + (await r.text()).slice(0, 120));
  const j = await r.json();
  // o boletim mais recente do período (abertura, intermediários ou fechamento)
  const v = (j.value || []).reduce((a, b) => (!a || b.dataHoraCotacao > a.dataHoraCotacao ? b : a), null);
  if (!v) throw new Error("sem cotação");
  return { compra: v.cotacaoCompra, venda: v.cotacaoVenda, dataHora: v.dataHoraCotacao, boletim: v.tipoBoletim };
}

async function cotacoes(request, ctx) {
  const cache = caches.default;
  const chave = new Request(new URL("/api/cotacoes", request.url).toString());
  const salvo = await cache.match(chave);
  if (salvo) return salvo;

  const hoje = new Date();
  const inicio = dataBcb(new Date(hoje.getTime() - 10 * 86400000));
  const fim = dataBcb(hoje);
  const res = await Promise.allSettled(MOEDAS.map((m) => ptax(m, inicio, fim)));
  const moedas = {};
  const erros = {};
  res.forEach((r, i) => { if (r.status === "fulfilled") moedas[MOEDAS[i]] = r.value; else erros[MOEDAS[i]] = String(r.reason && r.reason.message || r.reason); });
  const ok = Object.keys(moedas).length > 0;
  const corpo = JSON.stringify({ fonte: "Banco Central do Brasil (PTAX)", gerado: hoje.toISOString(), moedas, ...(ok ? {} : { erros }) });
  const resp = new Response(corpo, {
    status: ok ? 200 : 502,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": ok ? `public, max-age=${CACHE_SEG}` : "no-store" },
  });
  if (ok) ctx.waitUntil(cache.put(chave, resp.clone()));
  return resp;
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === "/api/cotacoes") {
      try {
        return await cotacoes(request, ctx);
      } catch (e) {
        return new Response(JSON.stringify({ erro: "cotação indisponível" }), {
          status: 502, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
        });
      }
    }
    return env.ASSETS.fetch(request);
  },
};
