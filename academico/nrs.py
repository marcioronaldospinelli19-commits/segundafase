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
