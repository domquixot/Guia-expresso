# Configuração geral do site. Troque aqui e rode: python3 build.py
SITE = {
    "nome": "Guia Expresso",
    "dominio": "guiaexpresso.com.br",          # trocar pelo domínio registrado
    "descricao": "Simples e rápido: tudo que você precisa saber hoje sobre dinheiro.",
    "email": "contato@guiaexpresso.com.br",    # criar com Cloudflare Email Routing (grátis)
    "adsense_client": "ca-pub-4806786379194922",  # conta do AdSense (liga o script no <head> e o ads.txt)
    "adsense_slot": "",                        # id do bloco de anúncio criado no AdSense; vazio = espaços ficam reservados
    "ga_id": "",
    "clarity_id": "",   # Microsoft Clarity (tempo na página, rolagem, gravações): ID do projeto, ex.: "abcd1234ef". Vazio = desligado.
    "cf_beacon": "3c7d85aa43bf48d4b8bc5bd3f907800f",   # Cloudflare Web Analytics                               # opcional: Google Analytics, ex.: "G-XXXXXXX"
    "ano": 2026,
    # Páginas de funil (/r/, tráfego pago). Desligadas até a aprovação do AdSense; mude para True para publicar de novo.
    "funis_ativos": False,
    # Quem assina cada guia. No artigo, use "autor: joao" ou "autor: redacao".
    # Sem o campo, vale autor_por_categoria. Critério: análise, planejamento e decisão financeira
    # (investimento, crédito, dívidas, orçamento, IR) = joao; notícias, consultas e calendários de benefícios = redacao.
    "autores": {
        "joao": {
            "nome": "João M. Valadares",
            "cargo": "Head de crédito estruturado na Acce Capital",
            "bio": "João M. Valadares é consultor corporativo e head de crédito estruturado na Acce Capital, com vasta experiência em Big Four e mercado de capitais.",
            "url": "/sobre/#autor",
            "foto": "/assets/autor-joao-m-valadares-v2.jpg",
            "tipo": "Person",
        },
        "redacao": {
            "nome": "Redação Guia Expresso",
            "bio": "A Redação do Guia Expresso acompanha calendários, regras e consultas de benefícios e direitos do trabalhador.",
            "url": "/sobre/",
            "foto": None,
            "tipo": "Organization",
        },
    },
    "autor_padrao": "redacao",
    "autor_por_categoria": {"imposto-de-renda": "joao", "mercado": "joao", "credito": "joao"},
    # Ordem dos "Guias principais" e atalhos: escolha da redação, não é ranking de leitura
    "destaques": [
        "/beneficios/abono-pis/",
        "/beneficios/valores-a-receber/",
        "/fgts/como-consultar-saldo/",
        "/fgts/saque-aniversario/",
        "/fgts/quando-posso-sacar/",
        "/seguro-desemprego/quem-tem-direito/",
        "/imposto-de-renda/isencao-ate-5-mil/",
    ],
}

# "menu": False = editoria ainda com 1 post: fica fora do menu, da home e do sitemap (o post continua no ar).
# Tire o campo quando a editoria tiver 3 posts ou mais.
# Categorias (nichos). Para ligar o 2º nicho, mude "ativo" de tecnologia para True.
CATEGORIAS = [
    {"slug": "fgts", "cores": ["#6b2f40", "#4a1f2c"], "emoji": "🏦", "nome": "FGTS", "nicho": "financas", "ativo": True,
     "descricao": "Saldo, saque-aniversário, saque-rescisão e todas as situações em que você pode sacar o FGTS."},
    {"slug": "seguro-desemprego", "menu": False, "cores": ["#6b2f40", "#4a1f2c"], "emoji": "☂️", "nome": "Seguro-desemprego", "nicho": "financas", "ativo": True,
     "descricao": "Quem tem direito, quantas parcelas, valores e como dar entrada no seguro-desemprego."},
    {"slug": "beneficios", "cores": ["#6b2f40", "#4a1f2c"], "emoji": "💰", "nome": "Benefícios", "nicho": "financas", "ativo": True,
     "descricao": "Bolsa Família, CadÚnico, BPC, PIS/Pasep, valores a receber e outros benefícios."},
    {"slug": "imposto-de-renda", "menu": False, "cores": ["#6b2f40", "#4a1f2c"], "emoji": "🦁", "nome": "Imposto de Renda", "nicho": "financas", "ativo": True,
     "descricao": "Quem declara, restituição, malha fina e deduções do Imposto de Renda."},
    {"slug": "direitos", "cores": ["#6b2f40", "#4a1f2c"], "emoji": "⚖️", "nome": "Direitos do trabalhador", "nicho": "financas", "ativo": True,
     "descricao": "Rescisão, férias, 13º salário e direitos de quem trabalha com carteira assinada."},
    # 2º nicho (desligado até ter conteúdo)
    {"slug": "mercado", "cores": ["#6b2f40", "#4a1f2c"], "emoji": "📈", "nome": "Mercado", "nicho": "financas", "ativo": True,
     "descricao": "Giro semanal do mercado: Ibovespa, dólar, juros, inflação e o que isso muda no seu bolso."},
    {"slug": "credito", "menu": False, "cores": ["#6b2f40", "#4a1f2c"], "emoji": "💳", "nome": "Crédito e dívidas", "nicho": "financas", "ativo": True,
     "descricao": "Cartão de crédito, empréstimos, juros e como sair das dívidas, com contas simples."},
    {"slug": "tecnologia", "cores": ["#6b2f40", "#4a1f2c"], "emoji": "📱", "nome": "Tecnologia", "nicho": "tecnologia", "ativo": False,
     "descricao": "Reviews e comparativos de projetores, fones, mouses, teclados e notebooks."},
]
