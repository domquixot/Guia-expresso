# Configuração geral do site. Troque aqui e rode: python3 build.py
SITE = {
    "nome": "Guia Expresso",
    "dominio": "guiaexpresso.com.br",          # trocar pelo domínio registrado
    "descricao": "Guias simples sobre FGTS, seguro-desemprego, benefícios, Imposto de Renda e direitos do trabalhador.",
    "email": "contato@guiaexpresso.com.br",    # criar com Cloudflare Email Routing (grátis)
    "adsense_client": "",                      # ex.: "ca-pub-1234567890123456" (deixe vazio até aprovar)
    "ga_id": "",                               # opcional: Google Analytics, ex.: "G-XXXXXXX"
    "ano": 2026,
    # Ordem das "Mais lidas" / consultas rápidas (temas que mais vendem anúncio primeiro)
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

# Categorias (nichos). Para ligar o 2º nicho, mude "ativo" de tecnologia para True.
CATEGORIAS = [
    {"slug": "fgts", "cores": ["#0b5cff", "#0a2d8f"], "emoji": "🏦", "nome": "FGTS", "nicho": "financas", "ativo": True,
     "descricao": "Saldo, saque-aniversário, saque-rescisão e todas as situações em que você pode sacar o FGTS."},
    {"slug": "seguro-desemprego", "cores": ["#00a859", "#00703c"], "emoji": "☂️", "nome": "Seguro-desemprego", "nicho": "financas", "ativo": True,
     "descricao": "Quem tem direito, quantas parcelas, valores e como dar entrada no seguro-desemprego."},
    {"slug": "beneficios", "cores": ["#ff7a00", "#d84a00"], "emoji": "💰", "nome": "Benefícios", "nicho": "financas", "ativo": True,
     "descricao": "Bolsa Família, CadÚnico, BPC, PIS/Pasep, valores a receber e outros benefícios."},
    {"slug": "imposto-de-renda", "cores": ["#7b2ff7", "#4a148c"], "emoji": "🦁", "nome": "Imposto de Renda", "nicho": "financas", "ativo": True,
     "descricao": "Quem declara, restituição, malha fina e deduções do Imposto de Renda."},
    {"slug": "direitos", "cores": ["#e11d48", "#9f1239"], "emoji": "⚖️", "nome": "Direitos do trabalhador", "nicho": "financas", "ativo": True,
     "descricao": "Rescisão, férias, 13º salário e direitos de quem trabalha com carteira assinada."},
    # 2º nicho (desligado até ter conteúdo)
    {"slug": "tecnologia", "cores": ["#0ea5e9", "#075985"], "emoji": "📱", "nome": "Tecnologia", "nicho": "tecnologia", "ativo": False,
     "descricao": "Reviews e comparativos de projetores, fones, mouses, teclados e notebooks."},
]
