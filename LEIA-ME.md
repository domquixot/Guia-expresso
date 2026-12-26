# Guia Expresso (guiaexpresso.com.br) · versão 3 (visual de portal)

Site estático em HTML puro. `src/` é a fonte, `dist/` é o que vai para o ar.

## Publicação automática (desde 10/12/2026)
Repositório GitHub domquixot/guia-expresso, ligado ao Cloudflare Pages (pasta de saída `dist`, sem comando de build).
Cada push na `main` publica sozinho. Desde 25/12/2026 nenhum texto novo vai direto para a `main`: terça sai um rascunho novo e quinta uma melhoria de guia, como pull request, e só entram depois do ok do Valadares. O Giro do mercado está pausado.

## Rodar o build
    python3 src/build.py

## Estrutura
- `src/config.py`: nome, domínio, AdSense, ordem das "Guias principais" (destaques), cores e ícones das categorias.
- `src/content/<categoria>/<slug>.html`: artigos. Metadados: titulo, descricao, cta (botão de ação), capa (frase da imagem), autor (joao ou redacao). Assinatura: guias de análise, planejamento e decisão financeira (investimento, crédito, dívidas, orçamento, IR) levam `autor: joao`; notícias, consultas e calendários de benefícios (PIS, FGTS, 13º, INSS, datas de pagamento) levam `autor: redacao`. Sem o campo, Imposto de Renda sai como João e o resto como Redação.
- Índice "Neste guia", caixa "Leia também", botões, tempo de leitura e capas são gerados sozinhos.
- `src/content/r/<tema>/p1-…, p2-…`: funis para tráfego pago (noindex). `anuncios: nao` = página de entrada limpa.
  Funis prontos: /r/pis/p1-consultar-pis/ · /r/fgts/p1-saldo-esquecido/ · /r/dinheiro-esquecido/p1-consultar-cpf/
- O nicho Tecnologia já existe em config.py (`"ativo": False`).

## Calculadoras (desde 11/12/2026)
- Calculadoras atuais: rescisão, saque-aniversário, abono PIS 2027 (ano-base 2025; trocar mínimo, teto e datas todo ano em `ferramentas.js`), juros e moedas.
- Páginas em `src/content/ferramentas/` com `tipo: ferramenta` (saem em /ferramentas/<arquivo>/). O código das calculadoras fica em `src/assets/ferramentas.js`.
- Menu ("calculadoras"), rodapé, lateral dos artigos e sitemap incluem as ferramentas sozinhos (lista FERRAMENTAS em build.py).
- Num artigo, `ferramenta: rescisao`, `saque`, `abono`, `juros` ou `moeda` põe uma chamada para a calculadora no fim do texto.
- Conversor: a cotação vem de /api/cotacoes, servida por `src/worker.js` (Worker da Cloudflare, só para /api/*), que tenta a PTAX do Banco Central e guarda 30 min. O Banco Central recusa (403) pedidos vindos de servidores fora do Brasil; nesse caso o Worker usa a referência do Banco Central Europeu (Frankfurter) e o navegador do leitor tenta a PTAX direto. Último recurso: AwesomeAPI. A página sempre mostra a fonte e a data.

## Padrão de texto para ser citado por IAs (GEO), desde 16/12/2026
- Abrir com `<div class="resposta">` de no máximo 2 linhas (~30 palavras): a resposta direta, com o número/data principal. O detalhe vai num parágrafo logo abaixo.
- Tabela com datas e valores sempre que o tema tiver (calendário, faixas, valores).
- Seção `<section class="faq">` no fim, com 3 a 5 perguntas curtas e respostas de 1 a 2 frases.
- Assinatura: o cargo do autor sai automático do campo `cargo` em config.py.

## Endereço oficial (desde 17/12/2026)
- Oficial: https://guiaexpresso.com.br/caminho/ (com barra final). Toda página indexável tem rel=canonical; páginas noindex (404, /r/) não têm.
- src/worker.js manda www, http, workers.dev, sem barra e /index.html para o oficial com 301.

## Regras desde a recusa do AdSense (25/12/2026)
- Todo guia tem link para o órgão ou a entidade responsável (lei, ministério, Caixa, BC, B3, Febraban), e cada número é conferido na lei ou no órgão.
- Editoria com menos de 3 posts leva `"menu": False` em config.py: some do menu, da home e do sitemap.
- Sem `adsense_slot`, nenhuma caixa "Publicidade" aparece.
- Página juntada a outra: apagar o arquivo e pôr o endereço antigo em MOVIDAS (`src/worker.js`).
