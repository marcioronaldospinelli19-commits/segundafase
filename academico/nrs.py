"""Relação de NRs conforme o catálogo vigente do MTE consultado em 28/11/2026.

As cargas são somente valores demonstrativos para a interface; a NR aplicável
define a capacitação conforme atividade, risco, função e modalidade.
"""

NORMAS = [
    (1, "Disposições gerais e gerenciamento de riscos ocupacionais", 8),
    (3, "Embargo e interdição", 8),
    (4, "Serviços especializados em segurança e em medicina do trabalho", 8),
    (5, "Comissão interna de prevenção de acidentes e de assédio — CIPA", 8),
    (6, "Equipamento de proteção individual — EPI", 4),
    (7, "Programa de controle médico de saúde ocupacional", 8),
    (8, "Edificações", 8),
    (9, "Avaliação e controle das exposições ocupacionais a agentes físicos, químicos e biológicos", 8),
    (10, "Segurança em instalações e serviços em eletricidade", 40),
    (11, "Transporte, movimentação, armazenagem e manuseio de materiais", 8),
    (12, "Segurança no trabalho em máquinas e equipamentos", 8),
    (13, "Caldeiras, vasos de pressão, tubulações e tanques metálicos de armazenamento", 8),
    (14, "Fornos", 8),
    (15, "Atividades e operações insalubres", 8),
    (16, "Atividades e operações perigosas", 8),
    (17, "Ergonomia", 8),
    (18, "Segurança e saúde no trabalho na indústria da construção", 6),
    (19, "Explosivos", 8),
    (20, "Segurança e saúde no trabalho com inflamáveis e combustíveis", 8),
    (21, "Trabalhos a céu aberto", 8),
    (22, "Segurança e saúde ocupacional na mineração", 8),
    (23, "Proteção contra incêndios", 8),
    (24, "Condições sanitárias e de conforto nos locais de trabalho", 8),
    (25, "Resíduos industriais", 8),
    (26, "Sinalização de segurança", 8),
    (28, "Fiscalização e penalidades", 8),
    (29, "Segurança e saúde no trabalho portuário", 8),
    (30, "Segurança e saúde no trabalho aquaviário", 8),
    (31, "Segurança e saúde no trabalho na agricultura, pecuária, silvicultura, exploração florestal e aquicultura", 8),
    (32, "Segurança e saúde no trabalho em serviços de saúde", 8),
    (33, "Segurança e saúde nos trabalhos em espaços confinados", 16),
    (34, "Condições e meio ambiente de trabalho na indústria da construção, reparação e desmonte naval", 8),
    (35, "Trabalho em altura", 8),
    (36, "Segurança e saúde no trabalho em empresas de abate e processamento de carnes e derivados", 8),
    (37, "Segurança e saúde em plataformas de petróleo", 8),
    (38, "Segurança e saúde no trabalho nas atividades de limpeza urbana e manejo de resíduos sólidos", 8),
]

CURSOS_DEMO = [{"id": str(n), "titulo": f"NR-{n} — {titulo}", "carga_horaria": str(horas)}
               for n, titulo, horas in NORMAS]

URL_NR1 = "https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-paritaria-permanente/arquivos/normas-regulamentadoras/nr-01-atualizada-2024-i-1.pdf"

MODALIDADE_EAD = {
    "classe": "ead",
    "filtros": "ead",
    "rotulo": "EAD ou semipresencial possível",
    "detalhe": "A parte teórica pode ser ofertada em EAD ou semipresencial se cumprir o Anexo II da NR-1. A parte prática só pode ser remota quando a NR específica permitir.",
    "base": URL_NR1,
    "base_rotulo": "NR-1, item 1.7.9 e Anexo II",
}

MODALIDADES_ESPECIAIS = {
    10: {
        "classe": "hibrido", "filtros": "ead pratica",
        "rotulo": "Teoria EAD; prática presencial obrigatória",
        "detalhe": "A NR-10 manda observar a NR-1 para os treinamentos e exige que o conteúdo prático seja presencial (item 10.9.13).",
        "base": "https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-paritaria-permanente/arquivos/normas-regulamentadoras/nr-10.pdf",
        "base_rotulo": "NR-10, itens 10.9.1 e 10.9.13",
    },
    18: {
        "classe": "hibrido", "filtros": "ead pratica",
        "rotulo": "NR-18 básico presencial; demais conforme conteúdo",
        "detalhe": "O treinamento básico da NR-18 é presencial (item 18.14.3). As demais capacitações seguem a NR-1 e o conteúdo específico, incluindo prática de máquinas e equipamentos.",
        "base": "https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-paritaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/nr-18-atualizada-2025-1.pdf",
        "base_rotulo": "NR-18, item 18.14",
    },
    31: {
        "classe": "hibrido", "filtros": "ead pratica",
        "rotulo": "Teoria EAD; prática presencial obrigatória",
        "detalhe": "A NR-31 admite EAD ou semipresencial conforme o Anexo II da NR-1, mas determina que o conteúdo prático seja presencial (itens 31.2.6.9 e 31.2.6.9.1).",
        "base": "https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-paritaria-permanente/arquivos/normas-regulamentadoras/nr-31-atualizada-2022-retif.pdf",
        "base_rotulo": "NR-31, itens 31.2.6.9 e 31.2.6.9.1",
    },
    33: {
        "classe": "hibrido", "filtros": "ead pratica",
        "rotulo": "Teoria EAD; prática presencial obrigatória",
        "detalhe": "A capacitação segue a NR-1. Para os treinamentos inicial e periódico, a NR-33 exige parte prática de no mínimo 50% da carga horária; como a NR-33 não autoriza prática remota, essa parte deve ocorrer presencialmente.",
        "base": "https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-paritaria-permanente/arquivos/normas-regulamentadoras/nr-33-atualizada-2022-_retificada.pdf",
        "base_rotulo": "NR-33, item 33.6 e Anexo III; NR-1, item 1.7.9.1",
    },
    35: {
        "classe": "presencial", "filtros": "presencial",
        "rotulo": "Treinamentos presenciais obrigatórios",
        "detalhe": "Os treinamentos inicial, periódico e eventual da NR-35 devem ser presenciais, conforme a alteração de 2026. Há regra de transição para cursos híbridos já em andamento.",
        "base": "https://www.gov.br/trabalho-e-emprego/pt-br/noticias-e-conteudo/2026/setembro/trabalho-em-altura-veja-o-que-muda-nos-treinamentos-e-nas-escadas-fixas-verticais",
        "base_rotulo": "MTE: atualização da NR-35 em 2026",
    },
}

SCENARIO_POR_NR = {
    1: "office", 3: "construction", 4: "office", 5: "meeting", 6: "construction",
    7: "health", 8: "construction", 9: "lab", 10: "electric", 11: "warehouse",
    12: "industrial", 13: "industrial", 14: "industrial", 15: "chemical", 16: "industrial",
    17: "office", 18: "construction", 19: "industrial", 20: "chemical", 21: "agriculture",
    22: "mining", 23: "fire", 24: "health", 25: "cleaning", 26: "warehouse",
    28: "office", 29: "marine", 30: "marine", 31: "agriculture", 32: "health",
    33: "confined", 34: "marine", 35: "height", 36: "industrial", 37: "offshore", 38: "cleaning",
}

def modalidade_nr(numero):
    """Retorna uma orientação de modalidade que pode ser filtrada no catálogo."""
    return MODALIDADES_ESPECIAIS.get(numero, MODALIDADE_EAD)
