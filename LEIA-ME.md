# Guia Expresso (guiaexpresso.com.br) · versão 3 (visual de portal)

Site estático em HTML puro. `src/` é a fonte, `dist/` é o que vai para o ar.

## Atualizar o site na Cloudflare
1. dash.cloudflare.com > Workers & Pages > projeto do site (delicate-queen-3479).
2. Envie uma nova versão com o conteúdo de `guiaexpresso-dist.zip` (o mesmo jeito de quando subiu a 1ª vez).
3. Abra guiaexpresso.com.br e recarregue (no celular, feche e abra a aba).

## Rodar o build
    python3 src/build.py

## Estrutura
- `src/config.py`: nome, domínio, AdSense, ordem das "Mais lidas" (destaques), cores e ícones das categorias.
- `src/content/<categoria>/<slug>.html`: artigos. Metadados: titulo, descricao, cta (botão de ação), capa (frase da imagem).
- Índice "Neste guia", caixa "Leia também", botões, tempo de leitura e capas são gerados sozinhos.
- `src/content/r/<tema>/p1-…, p2-…`: funis para tráfego pago (noindex). `anuncios: nao` = página de entrada limpa.
  Funis prontos: /r/pis/p1-consultar-pis/ · /r/fgts/p1-saldo-esquecido/ · /r/dinheiro-esquecido/p1-consultar-cpf/
- O nicho Tecnologia já existe em config.py (`"ativo": False`).
