// Guia Expresso: o site é estático (pasta dist). Este Worker responde /api/* e
// manda as cópias de endereço (www, http, workers.dev, sem barra final, /index.html)
// para o endereço oficial com 301. O resto é servido direto dos arquivos.
// /api/cotacoes: cotações PTAX do Banco Central (API Olinda, pública e gratuita), guardadas 30 min.

const MOEDAS = ["USD", "EUR", "GBP", "CAD", "AUD", "CHF", "JPY", "DKK", "NOK", "SEK"];
const OLINDA = "https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/";
const CACHE_SEG = 1800;
const CABECALHOS = {
  accept: "application/json, text/plain, */*",
  "accept-language": "pt-BR,pt;q=0.9",
  "user-agent": "Mozilla/5.0 (compatible; GuiaExpresso/1.0; +https://guiaexpresso.com.br)",
};

// Reserva: taxas de referência do Banco Central Europeu (via Frankfurter), se o Banco Central do Brasil não responder.
async function bce() {
  const r = await fetch("https://api.frankfurter.app/latest?from=BRL&to=" + MOEDAS.join(","), { headers: CABECALHOS, cf: { cacheTtl: CACHE_SEG } });
  if (!r.ok) throw new Error("BCE " + r.status);
  const j = await r.json();
  const moedas = {};
  for (const m of MOEDAS) {
    const x = j.rates && j.rates[m];
    if (x) moedas[m] = { compra: 1 / x, venda: 1 / x, dataHora: j.date + " 16:00", boletim: "referência diária" };
  }
  return { data: j.date, moedas };
}

function dataBcb(d) {
  // formato MM-DD-AAAA, no fuso de Brasília
  const p = new Intl.DateTimeFormat("en-US", { timeZone: "America/Sao_Paulo", year: "numeric", month: "2-digit", day: "2-digit" })
    .formatToParts(d).reduce((o, x) => ((o[x.type] = x.value), o), {});
  return `${p.month}-${p.day}-${p.year}`;
}

async function ptax(moeda, inicio, fim) {
  const url = `${OLINDA}CotacaoMoedaPeriodo(moeda=@moeda,dataInicial=@dataInicial,dataFinalCotacao=@dataFinalCotacao)` +
    `?@moeda='${moeda}'&@dataInicial='${inicio}'&@dataFinalCotacao='${fim}'&$format=json&$top=100`;
  const r = await fetch(url, { headers: CABECALHOS, cf: { cacheTtl: CACHE_SEG } });
  if (!r.ok) {
    const t = await r.text();
    throw new Error("BCB " + r.status + " " + ((t.match(/<title>([^<]*)/i) || [])[1] || t.slice(0, 80)).trim());
  }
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
  let fonte = "Banco Central do Brasil (PTAX)";
  if (!Object.keys(moedas).length) {
    try {
      const b = await bce();
      Object.assign(moedas, b.moedas);
      fonte = "Banco Central Europeu (referência diária)";
    } catch (e) { erros.BCE = String(e.message || e); }
  }
  const ok = Object.keys(moedas).length > 0;
  const corpo = JSON.stringify({ fonte, gerado: hoje.toISOString(), moedas, erros });
  const resp = new Response(corpo, {
    status: ok ? 200 : 502,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": ok ? `public, max-age=${CACHE_SEG}` : "no-store" },
  });
  if (ok) ctx.waitUntil(cache.put(chave, resp.clone()));
  return resp;
}

const OFICIAL = "guiaexpresso.com.br";

// Páginas juntadas a outras: endereço antigo -> novo (301).
const MOVIDAS = {
  "/fgts/como-sacar-saque-aniversario/": "/fgts/saque-aniversario/",
  "/fgts/saque-aniversario-demissao/": "/fgts/saque-aniversario/",
};

// Endereço oficial: https://guiaexpresso.com.br/caminho/ (com barra final nas páginas).
function enderecoOficial(url) {
  const local = url.hostname === "localhost" || url.hostname === "127.0.0.1";
  if (local || url.pathname.startsWith("/api/")) return null;
  let caminho = url.pathname.replace(/\/index\.html$/, "/");
  const ultimo = caminho.split("/").pop();
  if (ultimo && !ultimo.includes(".")) caminho += "/";
  caminho = caminho.replace(/\/{2,}/g, "/");
  caminho = MOVIDAS[caminho] || caminho;
  if (url.hostname === OFICIAL && url.protocol === "https:" && caminho === url.pathname) return null;
  return "https://" + OFICIAL + caminho + url.search;
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const destino = enderecoOficial(url);
    if (destino) return Response.redirect(destino, 301);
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
