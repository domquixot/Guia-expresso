#!/usr/bin/env python3
"""Gera o site estático em ../dist a partir de content/.

Metadados no topo de cada arquivo:
<!--
titulo: Título do artigo
descricao: Linha fina / resumo para o Google
data: 2026-12-07
atualizado: 2026-12-08           (opcional)
cta: Texto do botão|/link/        (opcional: botão de ação no topo, no fim e fixo no celular)
capa: Texto curto da capa         (opcional: frase grande da imagem do card)
tipo: artigo | pagina | funil | ferramenta  (padrão: artigo; ferramenta sai em /ferramentas/<arquivo>/)
anuncios: nao                     (funil: página de entrada limpa, sem anúncio)
autor: joao | redacao             (opcional: quem assina; sem o campo, vale a regra por categoria em config.py)
ferramenta: juros | moeda | rescisao | saque | abono         (artigo, opcional: caixa com link para a ferramenta no fim do texto)
relacionados: /url/,/url/         (ferramenta, opcional: guias ligados, mostrados no fim da página)
-->
Marcadores: [[AD]] = anúncio · [[CTA Texto|/link/]] = botão grande · [[LEIA]] = caixa "Leia também"
"""
import html, json, os, re, shutil, sys, unicodedata
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from config import SITE, CATEGORIAS  # noqa: E402

CONTENT = os.path.join(AQUI, "content")
DIST = os.path.join(os.path.dirname(AQUI), "dist")
BASE = "https://" + SITE["dominio"]
CATS = {c["slug"]: c for c in CATEGORIAS}
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]
E = html.escape


def slugify(t):
    t = unicodedata.normalize("NFKD", re.sub(r"<[^>]+>", "", t)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def data_br(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def ler(caminho):
    texto = open(caminho, encoding="utf-8").read()
    m = re.match(r"\s*<!--(.*?)-->", texto, re.S)
    meta = {}
    for linha in m.group(1).strip().splitlines():
        if ":" in linha:
            k, v = linha.split(":", 1)
            meta[k.strip()] = v.strip()
    meta.setdefault("tipo", "artigo")
    return meta, texto[m.end():].strip()


LOGO_ICONE = """<svg class="logo-ico" viewBox="0 0 512 512" aria-hidden="true"><rect width="512" height="512" rx="104" fill="#6b2f40"/><g fill="#fff"><rect x="112" y="124" width="62" height="264"/><rect x="112" y="124" width="196" height="56"/><rect x="112" y="228" width="170" height="54"/><rect x="112" y="332" width="196" height="56"/><rect x="330" y="262" width="80" height="22"/></g><path d="M338 132l64 104M402 132l-64 104" stroke="#fff" stroke-width="27"/></svg>"""


def logo(cls=""):
    return (f'<a class="logo {cls}" href="/" aria-label="{E(SITE["nome"])}">'
            '<span class="logo-txt"><span class="logo-nome">E<span class="logo-o">x</span>PRESSO</span>'
            '<span class="logo-sub">TUDO QUE VOCÊ PRECISA SABER HOJE</span></span></a>')


def ad_slot(pos="meio"):
    if SITE["adsense_client"] and SITE.get("adsense_slot"):
        return (f'<div class="ad ad-{pos}"><span class="ad-label">Publicidade</span>'
                f'<ins class="adsbygoogle" style="display:block" data-ad-client="{SITE["adsense_client"]}" '
                f'data-ad-slot="{SITE["adsense_slot"]}" data-ad-format="auto" data-full-width-responsive="true"></ins>'
                '<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></div>')
    return ""  # sem bloco de anúncio configurado, não mostra caixa vazia


def botao(texto, link, extra=""):
    ext = ' target="_blank" rel="noopener nofollow"' if link.startswith("http") else ""
    return f'<p class="cta-wrap {extra}"><a class="cta" href="{link}"{ext}>{E(texto)} <span>&rarr;</span></a></p>'


def capa_svg(a):
    """Miniatura limpa: cor da categoria + ícone no centro."""
    c = CATS[a["cat"]]
    c1, c2 = c["cores"]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
            '<rect width="400" height="400" fill="url(#g)"/><circle cx="330" cy="70" r="120" fill="#fff" opacity=".1"/>'
            f'<text x="200" y="225" font-family="Arial,Helvetica,sans-serif" font-weight="900" font-size="{max(34, min(64, 760 // max(1, len(c["nome"]))))}" fill="#fff" text-anchor="middle" letter-spacing="2">{E(c["nome"].upper())}</text>'
            '<rect x="150" y="262" width="100" height="10" fill="#fff" opacity=".55"/></svg>')


def autor_de(a=None):
    """Autor do artigo: campo "autor:" no topo do arquivo, senão a regra por categoria, senão o padrão."""
    chave = (a or {}).get("autor") or SITE["autor_por_categoria"].get((a or {}).get("cat", ""), SITE["autor_padrao"])
    return SITE["autores"].get(chave.strip().lower(), SITE["autores"][SITE["autor_padrao"]])


def autor_foto(au, tam=64):
    if au.get("foto"):
        return (f'<img class="autor-foto" src="{au["foto"]}" width="{tam}" height="{tam}" '
                f'alt="Foto de {E(au["nome"])}" loading="lazy">')
    return LOGO_ICONE


def autor_box(a=None):
    au = autor_de(a)
    titulo = au["nome"] if au["tipo"] == "Organization" else "Redação: " + au["nome"] + (", " + au["cargo"] if au.get("cargo") else "")
    return (f'<div class="autor-box">{autor_foto(au)}<div><strong>{E(titulo)}</strong>'
            f'<p>{E(au["bio"])} As fontes de cada texto estão no fim da página. <a href="/sobre/#como-escrevemos">Como escrevemos, revisamos e usamos IA</a>.</p></div></div>')


def capa_png(a):
    """Capa 1200x675 (16:9) do artigo, para Google Discover e redes. Gera uma vez e guarda em src/assets/capas/.
    Sem Pillow instalado, o artigo usa a imagem padrão do site."""
    rel = f"/assets/capas/{a['slug']}.png"
    fonte_png = os.path.join(AQUI, "assets", "capas", a["slug"] + ".png")
    if not os.path.exists(fonte_png):
        try:
            from PIL import Image, ImageDraw, ImageFont
        except ImportError:
            return None
        c = CATS[a["cat"]]
        W, H = 1200, 675
        hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
        c1, c2 = hexrgb(c["cores"][0]), hexrgb(c["cores"][1])
        img = Image.new("RGB", (W, H), c1)
        d = ImageDraw.Draw(img)
        for y in range(H):
            t = y / H
            d.line([(0, y), (W, y)], fill=tuple(round(c1[i] * (1 - t) + c2[i] * t) for i in range(3)))
        fontes = os.path.join(AQUI, "assets", "fonts")
        f_tag = ImageFont.truetype(os.path.join(fontes, "montserrat-latin-800-normal.woff2"), 34)
        f_tit = ImageFont.truetype(os.path.join(fontes, "montserrat-latin-800-normal.woff2"), 74)
        f_site = ImageFont.truetype(os.path.join(fontes, "roboto-latin-700-normal.woff2"), 30)
        d.text((80, 80), c["nome"].upper(), font=f_tag, fill=(255, 255, 255, 200))
        d.rectangle([80, 132, 180, 140], fill=(255, 255, 255))
        frase = a.get("capa") or a["titulo"]
        linhas, atual = [], ""
        for p in frase.split():
            teste = (atual + " " + p).strip()
            if d.textlength(teste, font=f_tit) > W - 160 and atual:
                linhas.append(atual)
                atual = p
            else:
                atual = teste
        linhas.append(atual)
        y = 190
        for ln in linhas[:4]:
            d.text((80, y), ln, font=f_tit, fill=(255, 255, 255))
            y += 92
        d.text((80, H - 90), SITE["nome"] + "  ·  " + SITE["dominio"], font=f_site, fill=(255, 255, 255))
        os.makedirs(os.path.dirname(fonte_png), exist_ok=True)
        img.save(fonte_png, optimize=True)
        shutil.copy(fonte_png, os.path.join(DIST, "assets", "capas", a["slug"] + ".png"))
    return rel


def head(titulo, descricao, url, extra="", noindex=False, ads=True, imagem=None):
    ads_js = ""
    if SITE["adsense_client"] and ads:
        ads_js = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client='
                  f'{SITE["adsense_client"]}" crossorigin="anonymous"></script>')
    ga = ""
    if SITE["ga_id"]:
        ga = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={SITE["ga_id"]}"></script>'
              f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}"
              f"gtag('js',new Date());gtag('config','{SITE['ga_id']}');</script>")
    if SITE.get("clarity_id"):
        ga += ("<script>(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};"
               "t=l.createElement(r);t.async=1;t.src='https://www.clarity.ms/tag/'+i;"
               "y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);})"
               f"(window,document,'clarity','script','{SITE['clarity_id']}');</script>")
    if SITE.get("cf_beacon"):
        ga += ("<script defer src='https://static.cloudflareinsights.com/beacon.min.js' "
               f"data-cf-beacon='{{\"token\": \"{SITE['cf_beacon']}\"}}'></script>")
    robots = "noindex,follow" if noindex else "index,follow,max-image-preview:large"
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(titulo)}</title>
<meta name="description" content="{E(descricao)}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#6b2f40">
{"" if noindex else f'<link rel="canonical" href="{BASE}{url}">'}
<meta property="og:type" content="article">
<meta property="og:title" content="{E(titulo)}">
<meta property="og:description" content="{E(descricao)}">
<meta property="og:url" content="{BASE}{url}">
<meta property="og:site_name" content="{E(SITE['nome'])}">
<meta property="og:locale" content="pt_BR">
<meta property="og:image" content="{BASE}{imagem or '/assets/og.png'}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="{675 if imagem else 630}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/roboto-latin-900-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/favicon.svg?v=2" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="stylesheet" href="/assets/style.css?v=10">
{ads_js}{ga}{extra}
</head>
"""


def cabecalho():
    links = "".join(f'<a href="/{c["slug"]}/" style="color:{c["cores"][0]}">{c["nome"].lower()}</a>' for c in CATEGORIAS if c["ativo"] and c.get("menu", True))
    links += '<a href="/ferramentas/">calculadoras</a>'
    return f"""<body>
<header class="topo">
  <div class="wrap topo-in">
    <button class="menu-btn" aria-label="Menu" onclick="document.body.classList.toggle('menu-aberto')"><span></span><span></span><span></span></button>
    {logo()}
    <span id="hoje" class="hoje"></span>
  </div>
</header>
<nav class="editorias"><div class="wrap editorias-in">{links}</div></nav>
<div class="gaveta" onclick="if(event.target===this)document.body.classList.remove('menu-aberto')"><div class="gaveta-in">
  <a href="/">Início</a>{"".join(f'<a href="/{c["slug"]}/">{c["nome"]}</a>' for c in CATEGORIAS if c["ativo"] and c.get("menu", True))}
  <a href="/ferramentas/">Calculadoras e ferramentas</a>
  <hr><a href="/sobre/">Sobre nós</a><a href="/contato/">Contato</a>
</div></div>
"""


def rodape(sticky=""):
    cats = "".join(f'<li><a href="/{c["slug"]}/">{c["nome"]}</a></li>' for c in CATEGORIAS if c["ativo"] and c.get("menu", True))
    return f"""<footer class="rodape">
  <div class="wrap rodape-in">
    <div>
      {logo("logo-claro")}
      <p>{E(SITE['descricao'])}</p>
      <p class="aviso">Site independente, sem ligação com o governo federal, a Caixa, o INSS ou a Receita Federal. Todos os serviços oficiais são gratuitos: desconfie de quem cobra para liberar benefícios.</p>
    </div>
    <div><h4>Assuntos</h4><ul>{cats}</ul></div>
    <div><h4>Ferramentas</h4><ul>{"".join(f'<li><a href="{u}">{E(n)}</a></li>' for u, n, _ in FERRAMENTAS)}</ul></div>
    <div><h4>Institucional</h4><ul>
      <li><a href="/sobre/">Sobre nós</a></li>
      <li><a href="/contato/">Contato</a></li>
      <li><a href="/politica-de-privacidade/">Política de privacidade</a></li>
      <li><a href="/termos-de-uso/">Termos de uso</a></li>
    </ul></div>
  </div>
  <p class="wrap copy">&copy; {SITE['ano']} {E(SITE['nome'])} · {E(SITE['dominio'])}</p>
</footer>
{sticky}
<div id="cookie-aviso" class="cookie" hidden>
  <p>Usamos cookies em anúncios e medição. <a href="/politica-de-privacidade/">Saiba mais</a></p>
  <button>Entendi</button>
</div>
<script src="/assets/site.js?v=4" defer></script>
</body>
</html>
"""


# Ferramentas (páginas em content/ferramentas/). Ordem = ordem no menu, rodapé e caixas.
FERRAMENTAS = [
    ("/ferramentas/calculadora-de-rescisao/", "Calculadora de rescisão", "rescisao"),
    ("/ferramentas/calculadora-saque-aniversario/", "Calculadora do saque-aniversário", "saque"),
    ("/ferramentas/calculadora-abono-pis/", "Calculadora do abono PIS 2027", "abono"),
    ("/ferramentas/calculadora-de-juros-compostos/", "Calculadora de juros compostos", "juros"),
    ("/ferramentas/conversor-de-moedas/", "Conversor de moedas", "moeda"),
]
FERR_TXT = {
    "rescisao": ("Calculadora de rescisão", "Saldo de salário, aviso, 13º, férias e multa do FGTS em cada tipo de saída."),
    "saque": ("Calculadora do saque-aniversário", "Quanto você recebe por ano e quanto ficaria preso numa demissão."),
    "abono": ("Calculadora do abono PIS 2027", "Veja se tem direito, o valor e a data do pagamento."),
    "juros": ("Calculadora de juros compostos", "Simule quanto um valor rende com aportes mensais, mês a mês."),
    "moeda": ("Conversor de moedas", "Dólar, euro e outras moedas em reais, com a cotação do Banco Central."),
}


def caixa_ferramentas(atual=None):
    itens = "".join(f'<li><a href="{u}">{E(n)}</a></li>' for u, n, _ in FERRAMENTAS if u != atual)
    return f'<div class="caixa"><h4 class="titulo-secao">Calculadoras</h4><ul class="lista-ferr">{itens}</ul></div>'


def chamada_ferramenta(chave):
    url = next((u for u, _, k in FERRAMENTAS if k == chave), None)
    if not url:
        return ""
    nome, txt = FERR_TXT[chave]
    return (f'<a class="chamada-ferr" href="{url}"><span class="chamada-ico">{"%" if chave == "juros" else "$"}</span>'
            f'<span><strong>Faça a conta: {E(nome)}</strong><br>{E(txt)}</span></a>')


def card(a, grande=False):
    return (f'<article class="item"><a href="{a["url"]}"><div class="item-txt"><span class="kicker" style="color:{CATS[a["cat"]]["cores"][0]}">'
            f'{CATS[a["cat"]]["nome"]}</span><h3>{E(a["titulo"])}</h3><p>{E(a["descricao"])}</p></div>'
            f'<img src="/assets/capas/{a["slug"]}.svg" alt="" loading="lazy" width="110" height="110"></a></article>')


def topicos(a, n=3):
    return re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', a["corpo_final"])[:n]


def manchete(a, principal=False):
    cor = CATS[a["cat"]]["cores"][0]
    bullets = "".join(f'<li><a href="{a["url"]}#{i}">{re.sub(r"^\d+\.\s*", "", t)}</a></li>' for i, t in topicos(a) if "pergunta" not in i)
    cls = "manchete principal" if principal else "manchete"
    estilo = f' style="color:{cor}"' if principal else ""
    return (f'<section class="{cls}"><a class="kicker" href="/{a["cat"]}/" style="color:{cor}">{CATS[a["cat"]]["nome"]}</a>'
            f'<h2><a href="{a["url"]}"{estilo}>{E(a["titulo"])}</a></h2><p class="resumo">{E(a["descricao"])}</p>'
            f'<ul class="topicos" style="--cor:{cor}">{bullets}</ul></section>')


def lista_numerada(artigos):
    return "".join(f'<li><a href="{x["url"]}"><b>{i}</b><span>{E(x["titulo"])}</span></a></li>'
                   for i, x in enumerate(artigos, 1))


def item_data(a):
    c = CATS[a["cat"]]
    return (f'<article class="item item-data"><a href="{a["url"]}"><div class="item-txt"><span class="kicker" style="color:{c["cores"][0]}">'
            f'{c["nome"]} · {data_br(a["data"])}</span><h3>{E(a["titulo"])}</h3><p>{E(a["descricao"])}</p></div>'
            f'<img src="/assets/capas/{a["slug"]}.svg" alt="" loading="lazy" width="110" height="110"></a></article>')


def consultas(artigos):
    out = ""
    for a in artigos:
        if a.get("cta"):
            c = CATS[a["cat"]]
            out += (f'<a class="consulta" href="{a["url"]}" style="--c1:{c["cores"][0]};--c2:{c["cores"][1]}">'
                    f'<span class="consulta-ico">{c["emoji"]}</span><span>{E(a.get("capa") or a["titulo"])}</span></a>')
    return out


def compartilhar(url, titulo):
    u = BASE + url
    return (f'<div class="share"><span>Compartilhe:</span>'
            f'<a class="sh-wa" href="https://wa.me/?text={E(titulo)}%20{u}" target="_blank" rel="noopener">WhatsApp</a>'
            f'<a class="sh-fb" href="https://www.facebook.com/sharer/sharer.php?u={u}" target="_blank" rel="noopener">Facebook</a>'
            f'<button class="sh-cp" data-url="{u}">Copiar link</button></div>')


def escrever(url, conteudo):
    destino = os.path.join(DIST, url.strip("/"), "index.html") if url != "/" else os.path.join(DIST, "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, "w", encoding="utf-8").write(conteudo)


def preparar_corpo(a, leia):
    corpo = a["corpo"]
    toc = []

    def h2(m):
        txt = m.group(1)
        i = slugify(txt)
        if "pergunta" not in i:
            toc.append((i, re.sub(r"<[^>]+>", "", txt)))
        return f'<h2 id="{i}">{txt}</h2>'
    corpo = re.sub(r"<h2>(.*?)</h2>", h2, corpo)
    if "[[LEIA]]" not in corpo and leia:
        partes = corpo.split("<h2 ", 3)
        if len(partes) == 4:
            corpo = "<h2 ".join(partes[:3]) + "[[LEIA]]<h2 " + partes[3]
    if leia:
        corpo = corpo.replace("[[LEIA]]", f'<aside class="leia"><span>Leia também</span><a href="{leia["url"]}">{E(leia["titulo"])}</a></aside>', 1)
    corpo = corpo.replace("[[AD]]", ad_slot())
    corpo = re.sub(r"\[\[CTA (.+?)\|(.+?)\]\]", lambda m: botao(m.group(1), m.group(2)), corpo)
    indice = ""
    if len(toc) >= 3:
        indice = ('<nav class="indice"><strong>Neste guia</strong><ol>' +
                  "".join(f'<li><a href="#{i}">{E(t)}</a></li>' for i, t in toc) + "</ol></nav>")
    topo = ""
    if a.get("cta"):
        t, l = a["cta"].split("|", 1)
        topo = botao(t, l)
    if "<!--fim-ferramenta-->" in corpo:
        fim = corpo.index("<!--fim-ferramenta-->")
        corpo = corpo[:fim] + indice + corpo[fim:]
    elif corpo.startswith('<div class="resposta">'):
        fim = corpo.index("</div>") + len("</div>")
        corpo = corpo[:fim] + topo + indice + corpo[fim:]
    else:
        corpo = topo + indice + corpo
    palavras = len(re.sub(r"<[^>]+>", " ", corpo).split())
    return corpo, max(1, round(palavras / 200))


def build():
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    shutil.copytree(os.path.join(AQUI, "assets"), os.path.join(DIST, "assets"))
    for f in os.listdir(os.path.join(AQUI, "raiz")):
        shutil.copy(os.path.join(AQUI, "raiz", f), DIST)
    os.makedirs(os.path.join(DIST, "assets", "capas"), exist_ok=True)

    artigos, paginas, funis, ferramentas = [], [], [], []
    for raiz, _, arquivos in os.walk(CONTENT):
        for nome in sorted(arquivos):
            if not nome.endswith(".html"):
                continue
            caminho = os.path.join(raiz, nome)
            meta, corpo = ler(caminho)
            rel = os.path.relpath(caminho, CONTENT)[:-5].replace(os.sep, "/")
            item = dict(meta, corpo=corpo, url=f"/{rel}/", slug=rel.replace("/", "-"))
            if meta["tipo"] == "pagina":
                item["url"] = f"/{os.path.basename(rel)}/"
                paginas.append(item)
            elif meta["tipo"] == "funil":
                funis.append(item)
            elif meta["tipo"] == "ferramenta":
                item["url"] = f"/ferramentas/{os.path.basename(rel)}/"
                ferramentas.append(item)
            else:
                item["cat"] = rel.split("/")[0]
                artigos.append(item)
    ordem = SITE.get("destaques", [])
    pos = lambda a: ordem.index(a["url"]) if a["url"] in ordem else 99
    artigos.sort(key=lambda a: pos(a))
    artigos.sort(key=lambda a: a.get("atualizado", a["data"]), reverse=True)
    com_artigo = {a["cat"] for a in artigos}
    for c in CATEGORIAS:
        if c["slug"] not in com_artigo:
            c["ativo"] = False
    principais = sorted(artigos, key=pos)
    recentes_g = sorted(artigos, key=lambda a: a["data"], reverse=True)

    for a in artigos:
        open(os.path.join(DIST, "assets", "capas", a["slug"] + ".svg"), "w", encoding="utf-8").write(capa_svg(a))
        a["capa_png"] = capa_png(a)

    # ---------- artigos ----------
    for a in artigos:
        cat = CATS[a["cat"]]
        atual = a.get("atualizado", a["data"])
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["titulo"],
              "description": a["descricao"], "datePublished": a["data"], "dateModified": atual,
              "inLanguage": "pt-BR", "mainEntityOfPage": BASE + a["url"],
              "image": BASE + (a["capa_png"] or f"/assets/capas/{a['slug']}.svg"),
              "author": {"@type": autor_de(a)["tipo"], "name": autor_de(a)["nome"], "url": BASE + autor_de(a)["url"],
                         "description": autor_de(a)["bio"], **({"jobTitle": autor_de(a)["cargo"]} if autor_de(a).get("cargo") else {})},
              "publisher": {"@type": "Organization", "name": SITE["nome"]}}
        crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": cat["nome"], "item": f"{BASE}/{cat['slug']}/"},
            {"@type": "ListItem", "position": 3, "name": a["titulo"]}]}
        extra = (f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
                 f'<script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>')
        outros = [x for x in artigos if x is not a]
        relacionados = [x for x in outros if x["cat"] == a["cat"]][:3]
        relacionados += [x for x in outros if x not in relacionados][:3 - len(relacionados)]
        leia = next((x for x in principais if x is not a and x not in relacionados), outros[0] if outros else None)
        corpo, minutos = preparar_corpo(a, leia)
        a["corpo_final"] = corpo
        fim = sticky = ""
        if a.get("cta"):
            t, l = a["cta"].split("|", 1)
            fim = botao(t, l)
            ext = ' target="_blank" rel="noopener nofollow"' if l.startswith("http") else ""
            sticky = f'<div class="barra-cta"><a href="{l}"{ext}>{E(t)} &rarr;</a></div>'
        pagina = head(a["titulo"], a["descricao"], a["url"], extra, imagem=a["capa_png"]) + cabecalho() + f"""
<main class="wrap layout">
  <article class="post">
    <nav class="migalhas"><a href="/">Início</a> › <a href="/{cat['slug']}/">{cat['nome']}</a></nav>
    <span class="tag tag-{a['cat']}">{cat['nome']}</span>
    <h1>{E(a['titulo'])}</h1>
    <p class="linha-fina">{E(a['descricao'])}</p>
    <div class="meta">
      <span class="autor-mini">{autor_foto(autor_de(a), 34)}</span>
      <span>Por <a href="{autor_de(a)['url']}">{E(autor_de(a)['nome'])}</a>{(", <em>" + E(autor_de(a)["cargo"]) + "</em>") if autor_de(a).get("cargo") else ""}<br><small>Publicado em {data_br(a['data'])}{(" · atualizado em " + data_br(atual)) if atual != a['data'] else ""} · {minutos} min de leitura</small></span>
    </div>
    {ad_slot('topo')}
    <div class="texto">
{corpo}
    </div>
    {chamada_ferramenta(a.get('ferramenta', ''))}
    {fim}
    {compartilhar(a['url'], a['titulo'])}
    {autor_box(a)}
    <p class="nota">Conteúdo informativo, não substitui a orientação dos órgãos oficiais. Viu algo desatualizado? <a href="/contato/">Avise a gente</a>.</p>
    {ad_slot('fim')}
    <section class="relacionados"><h2 class="titulo-secao">Leia também</h2><div class="grade">{''.join(card(x) for x in relacionados)}</div></section>
  </article>
  <aside class="lateral">
    {ad_slot('lateral')}
    <div class="caixa"><h4 class="titulo-secao">Guias principais</h4><ol class="numerada">{lista_numerada(principais[:5])}</ol></div>
    {caixa_ferramentas()}
    <div class="caixa"><h4 class="titulo-secao">Mais recentes</h4><div class="grade mini">{''.join(item_data(x) for x in [y for y in recentes_g if y is not a][:4])}</div></div>
  </aside>
</main>
""" + rodape(sticky)
        escrever(a["url"], pagina)

    # ---------- funis (tráfego pago) ----------
    if not SITE.get("funis_ativos", True):
        funis = []
    for f in funis:
        com_ads = f.get("anuncios", "sim") != "nao"
        corpo = f["corpo"].replace("[[AD]]", ad_slot() if com_ads else "")
        corpo = re.sub(r"\[\[CTA (.+?)\|(.+?)\]\]", lambda m: botao(m.group(1), m.group(2), "cta-funil"), corpo)
        pagina = head(f["titulo"], f["descricao"], f["url"], noindex=True, ads=com_ads) + cabecalho() + f"""
<main class="wrap funil">
  <article class="post">
    <span class="tag tag-beneficios">{E(f.get('selo', 'Benefícios'))}</span>
    <h1>{E(f['titulo'])}</h1>
    <p class="meta-funil">Atualizado em {data_br(f.get('atualizado', f['data']))}</p>
    {ad_slot('topo') if com_ads else ''}
    <div class="texto">
{corpo}
    </div>
    {autor_box(f)}
  </article>
</main>
""" + rodape()
        escrever(f["url"], pagina)

    # ---------- ferramentas (calculadoras) ----------
    por_url = {a["url"]: a for a in artigos}
    ordem_f = [u for u, _, _ in FERRAMENTAS]
    ferramentas.sort(key=lambda f: ordem_f.index(f["url"]) if f["url"] in ordem_f else 99)
    for f in ferramentas:
        atual = f.get("atualizado", f["data"])
        au = autor_de(f)
        app = {"@context": "https://schema.org", "@type": "WebApplication", "name": f["titulo"], "description": f["descricao"],
               "url": BASE + f["url"], "applicationCategory": "FinanceApplication", "operatingSystem": "Qualquer navegador",
               "inLanguage": "pt-BR", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"},
               "author": {"@type": au["tipo"], "name": au["nome"], "url": BASE + au["url"]},
               "publisher": {"@type": "Organization", "name": SITE["nome"]}, "dateModified": atual}
        crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Calculadoras", "item": BASE + "/ferramentas/"},
            {"@type": "ListItem", "position": 3, "name": f["titulo"]}]}
        extra = (f'<script type="application/ld+json">{json.dumps(app, ensure_ascii=False)}</script>'
                 f'<script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>'
                 '<script src="/assets/ferramentas.js?v=4" defer></script>')
        rel_urls = [u.strip() for u in f.get("relacionados", "").split(",") if u.strip()]
        relacionados = [por_url[u] for u in rel_urls if u in por_url][:3]
        corpo, _ = preparar_corpo(f, None)
        titulo_seo = f.get("titulo_seo", f["titulo"])
        pagina = head(titulo_seo, f["descricao"], f["url"], extra) + cabecalho() + f"""
<main class="wrap layout">
  <article class="post">
    <nav class="migalhas"><a href="/">Início</a> › <a href="/ferramentas/">Calculadoras</a></nav>
    <span class="tag">Calculadora grátis</span>
    <h1>{E(f['titulo'])}</h1>
    <p class="linha-fina">{E(f['descricao'])}</p>
    <div class="texto">
{corpo}
    </div>
    {compartilhar(f['url'], f['titulo'])}
    <div class="meta meta-ferr">
      <span class="autor-mini">{autor_foto(au, 34)}</span>
      <span>Por <a href="{au['url']}">{E(au['nome'])}</a><br><small>Atualizado em {data_br(atual)}</small></span>
    </div>
    {autor_box(f)}
    <p class="nota">Ferramenta gratuita e informativa. Os resultados são simulações, não substituem o cálculo oficial e não são recomendação de investimento. Viu algo errado? <a href="/contato/">Avise a gente</a>.</p>
    {ad_slot('fim')}
    {f'<section class="relacionados"><h2 class="titulo-secao">Guias relacionados</h2><div class="grade">{"".join(card(x) for x in relacionados)}</div></section>' if relacionados else ''}
  </article>
  <aside class="lateral">
    {caixa_ferramentas(f['url'])}
    <div class="caixa"><h4 class="titulo-secao">Guias principais</h4><ol class="numerada">{lista_numerada(principais[:5])}</ol></div>
  </aside>
</main>
""" + rodape()
        escrever(f["url"], pagina)
    if ferramentas:
        lista_f = "".join(
            f'<a class="chamada-ferr" href="{f["url"]}"><span class="chamada-ico">{"%" if "juros" in f["url"] else "$"}</span>'
            f'<span><strong>{E(f["titulo"])}</strong><br>{E(f["descricao"])}</span></a>' for f in ferramentas)
        hub = head(f"Calculadoras financeiras grátis | {SITE['nome']}",
                   "Calculadoras grátis de rescisão, saque-aniversário do FGTS, abono PIS e juros compostos, além de conversor de moedas.",
                   "/ferramentas/") + cabecalho() + f"""
<main class="wrap estreito"><article class="post"><h1>Calculadoras e ferramentas</h1>
<p class="linha-fina">Ferramentas grátis para fazer as contas do dia a dia, direto no celular.</p>
<div class="lista-chamadas">{lista_f}</div></article></main>
""" + rodape()
        escrever("/ferramentas/", hub)

    # ---------- páginas institucionais ----------
    for p in paginas:
        troca = lambda t: t.replace("{{email}}", SITE["email"]).replace("{{nome}}", SITE["nome"]).replace("{{dominio}}", SITE["dominio"])
        pagina = head(troca(p["titulo"]) + " | " + SITE["nome"], p["descricao"], p["url"]) + cabecalho() + f"""
<main class="wrap estreito">
  <article class="post">
    <h1>{E(troca(p['titulo']))}</h1>
    <div class="texto">
{troca(p['corpo'])}
    </div>
  </article>
</main>
""" + rodape()
        escrever(p["url"], pagina)

    # ---------- categorias ----------
    for c in CATEGORIAS:
        if not c["ativo"]:
            continue
        lista = [a for a in artigos if a["cat"] == c["slug"]]
        pagina = head(f"{c['nome']}: guias, regras e como consultar | {SITE['nome']}", c["descricao"], f"/{c['slug']}/", noindex=not c.get("menu", True)) + cabecalho() + f"""
<main class="wrap">
  <header class="cat-topo" style="--c1:{c['cores'][0]};--c2:{c['cores'][1]}"><span class="cat-ico">{c['emoji']}</span><div><h1>{c['nome']}</h1><p>{E(c['descricao'])}</p></div></header>
  {ad_slot('topo')}
  <div class="grade">{''.join(card(a) for a in lista)}</div>
</main>
""" + rodape()
        escrever(f"/{c['slug']}/", pagina)

    # ---------- home ----------
    recentes = sorted(artigos, key=lambda a: a["data"], reverse=True)
    principal, resto = recentes[0], recentes[1:]
    blocos = ""
    for i, a in enumerate(resto[:4]):
        blocos += manchete(a)
        if i == 1:
            blocos += ad_slot("faixa")
    ultimas = "".join(item_data(a) for a in resto[4:10])
    secoes = ""
    for c in CATEGORIAS:
        lista = [a for a in recentes if a["cat"] == c["slug"]]
        if c["ativo"] and c.get("menu", True) and lista:
            secoes += (f'<section class="editoria"><h2 class="editoria-titulo" style="--cor:{c["cores"][0]}"><a href="/{c["slug"]}/">{c["nome"]}</a></h2>'
                       f'{"".join(card(a) for a in lista[:4])}<a class="ver-mais" href="/{c["slug"]}/" style="color:{c["cores"][0]}">Ver tudo de {c["nome"]} &rarr;</a></section>')
    home = head(f"{SITE['nome']}: simples e rápido", SITE["descricao"], "/",
                f'<link rel="alternate" type="application/rss+xml" title="{E(SITE["nome"])}" href="/feed.xml">') + cabecalho() + f"""
<main class="home">
  <h1 class="sr">{E(SITE['nome'])}: FGTS, PIS, benefícios e direitos explicados</h1>
  <div class="wrap home-topo">
    <div class="home-principal">
      <span class="selo-novo">Novo · {data_br(principal['data'])}</span>
      {manchete(principal, principal=True)}
    </div>
    <aside class="home-lateral">
      <div class="caixa"><h4 class="titulo-secao">Guias principais</h4><ol class="numerada">{lista_numerada(principais[:5])}</ol></div>
      <nav class="atalhos">{consultas(principais[:4])}</nav>
      {caixa_ferramentas()}
    </aside>
  </div>
  {ad_slot('faixa')}
  <div class="wrap estreito manchetes">
    {blocos}
  </div>
  {f'<section class="wrap estreito ultimas"><h2 class="titulo-secao">Últimas publicações</h2><div class="grade">{ultimas}</div><a class="ver-mais" href="/ultimas/">Ver todas as publicações &rarr;</a></section>' if ultimas else ''}
  <div class="wrap editorias-grade">{secoes}</div>
</main>
""" + rodape()
    escrever("/", home)

    # ---------- arquivo + RSS ----------
    arq = head(f"Últimas publicações | {SITE['nome']}", "Todos os guias do " + SITE["nome"] + ", do mais novo ao mais antigo.", "/ultimas/") + cabecalho() + f"""
<main class="wrap estreito"><article class="post"><h1>Últimas publicações</h1>
<div class="grade">{"".join(item_data(a) for a in recentes)}</div></article></main>
""" + rodape()
    escrever("/ultimas/", arq)
    itens = "".join(
        f"<item><title>{E(a['titulo'])}</title><link>{BASE}{a['url']}</link><guid>{BASE}{a['url']}</guid>"
        f"<pubDate>{date.fromisoformat(a['data']).strftime('%a, %d %b %Y')} 12:00:00 -0300</pubDate>"
        f"<description>{E(a['descricao'])}</description></item>" for a in recentes[:20])
    open(os.path.join(DIST, "feed.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{E(SITE["nome"])}</title>'
        f'<link>{BASE}/</link><description>{E(SITE["descricao"])}</description><language>pt-BR</language>{itens}</channel></rss>\n')

    # ---------- 404, sitemap, robots, ads.txt ----------
    p404 = head("Página não encontrada | " + SITE["nome"], "Página não encontrada.", "/404.html", noindex=True) + cabecalho() + f"""
<main class="wrap estreito"><article class="post"><h1>Página não encontrada</h1>
<p>O endereço pode ter mudado. Veja os guias principais:</p><div class="grade">{"".join(card(a) for a in principais[:5])}</div></article></main>
""" + rodape()
    open(os.path.join(DIST, "404.html"), "w", encoding="utf-8").write(p404)
    hoje = date.today().isoformat()
    urls = [("/", hoje), ("/ultimas/", hoje)] + [(f"/{c['slug']}/", hoje) for c in CATEGORIAS if c["ativo"] and c.get("menu", True)]
    urls += [(a["url"], a.get("atualizado", a["data"])) for a in artigos] + [(p["url"], p.get("atualizado", p["data"])) for p in paginas]
    if ferramentas:
        urls += [("/ferramentas/", max(f.get("atualizado", f["data"]) for f in ferramentas))]
        urls += [(f["url"], f.get("atualizado", f["data"])) for f in ferramentas]
    sm = "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{d}</lastmod></url>" for u, d in urls)
    open(os.path.join(DIST, "sitemap.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    open(os.path.join(DIST, "robots.txt"), "w", encoding="utf-8").write(
        f"User-agent: *\nAllow: /\nDisallow: /r/\n\nSitemap: {BASE}/sitemap.xml\n")
    if SITE["adsense_client"]:
        pub = SITE["adsense_client"].replace("ca-", "")
        linha = f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n"
    else:
        linha = "# ads.txt do Guia Expresso: a linha do Google entra aqui quando adsense_client for preenchido em config.py\n"
    open(os.path.join(DIST, "ads.txt"), "w", encoding="utf-8").write(linha)
    print(f"OK: {len(artigos)} artigos, {len(paginas)} páginas, {len(ferramentas)} ferramentas, {len(funis)} páginas de funil -> {DIST}")


if __name__ == "__main__":
    build()
