import csv
import io
import json
import os
import re
import secrets
from datetime import date, timedelta

from django.contrib import messages
from django.http import HttpResponse
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import ensure_csrf_cookie

from . import storage
from .models import Lead
from .nrs import NORMAS, SCENARIO_POR_NR, modalidade_nr

MTE_NRS_URL = "https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-paritaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes"

NR18_CURSOS_ESPECIFICOS = [
    {
        "slug": "nr18-cadeira-suspensa",
        "titulo": "NR-18 · Cadeira suspensa (balancim individual)",
        "carga": "16 horas iniciais · mínimo de 8 horas práticas · reciclagem de 8 horas anual",
        "resumo": "Operação e descida segura, ancoragem, inspeção, SPIQ independente, procedimentos e autorresgate.",
        "modulos": ["Inspeção e identificação da cadeira, cabos, trava e capacidade", "Ancoragem da cadeira e ponto independente do SPIQ", "Montagem de conexão, operação e técnicas de descida", "Prática supervisionada, emergência e técnicas de autorresgate"],
        "base": "NR-18, Anexo I (capacitação para utilização de cadeira suspensa) e itens 18.12.43 a 18.12.47",
    },
    {
        "slug": "nr18-andaime-suspenso-balancim",
        "titulo": "NR-18 · Andaime suspenso (balancim)",
        "carga": "Carga horária definida pelo empregador conforme atividade e risco",
        "resumo": "Rotina de verificação diária, sistema de suspensão, estabilidade, capacidade de carga e prevenção de quedas.",
        "modulos": ["Partes do andaime, projeto, pontos de fixação e capacidade", "Verificação de cabos, guinchos, contrapesos e nivelamento", "Inspeção diária pelos usuários e registro de anomalias", "Prática no equipamento, SPIQ independente, isolamento e resposta a emergências"],
        "base": "NR-18, itens 18.12.18 a 18.12.28; treinamento e procedimentos de verificação diária no item 18.12.23.1",
    },
    {
        "slug": "nr18-operador-grua",
        "titulo": "NR-18 · Operador de grua",
        "carga": "80 horas iniciais · mínimo de 40 horas práticas · estágio supervisionado de 90 dias",
        "resumo": "Operação, inspeção diária, sinalização, amarração, cargas suspensas, dispositivos de segurança e riscos próximos a redes elétricas.",
        "modulos": ["Componentes, limites, inspeção diária e dispositivos de segurança", "Sinalização por gestos e rádio; isolamento da área de carga", "Amarração, capacidade, plano de cargas e prevenção de acidentes", "Prática supervisionada; estágio de 90 dias e regra de dispensa por experiência conforme NR-18"],
        "base": "NR-18, Anexo I, Quadros de capacitação, itens 1.2 e 1.2.1",
    },
    {
        "slug": "nr18-elevador-cremalheira",
        "titulo": "NR-18 · Operador de elevador cremalheira",
        "carga": "16 horas iniciais para operador de elevador; reciclagem de 4 horas anual",
        "resumo": "Capacitação compatível com o equipamento do canteiro, comandos, limites, intertravamentos, inspeção e emergência.",
        "modulos": ["Modelo do equipamento, manual, limites de operação e capacidade", "Comandos, portas, intertravamentos, freios e dispositivos de emergência", "Inspeção pré-uso, comunicação, embarque e transporte de cargas/pessoas", "Prática no modelo utilizado e procedimento para falha ou emergência"],
        "base": "NR-18, itens 18.14.1 e 18.14.2 e Anexo I (operador de elevador)",
    },
]

def whatsapp_comercial():
    numero = re.sub(r"\D", "", os.environ.get("MRS_WHATSAPP", "19993158706"))
    return numero if numero.startswith("55") else "55" + numero

def admin_required(view):
    def wrapped(request, *args, **kwargs):
        if not request.session.get("mrs_admin"):
            return redirect("painel_login")
        return view(request, *args, **kwargs)
    return wrapped

def painel_login(request):
    if not os.environ.get("MRS_ADMIN_PASSWORD"):
        return render(request, "painel_login.html", {"indisponivel": True}, status=503)
    if request.method == "POST":
        username, password = request.POST.get("usuario", ""), request.POST.get("senha", "")
        if secrets.compare_digest(username, os.environ.get("MRS_ADMIN_USER", "mrs")) and secrets.compare_digest(password, os.environ["MRS_ADMIN_PASSWORD"]):
            request.session.cycle_key()
            request.session["mrs_admin"] = True
            return redirect("dashboard")
        messages.error(request, "Usuário ou senha incorretos.")
    return render(request, "painel_login.html")

def painel_logout(request):
    request.session.flush()
    return redirect("home")

@ensure_csrf_cookie
def home(request):
    cursos = [{"numero": n, "titulo": titulo, "icone": ICONES_NR[idx % len(ICONES_NR)], "modalidade": modalidade_nr(n), "cenario": SCENARIO_POR_NR.get(n, "industrial")} for idx, (n, titulo, _) in enumerate(NORMAS)]
    return render(request, "home.html", {"cursos": cursos, "whatsapp": whatsapp_comercial(), "email_vendas": os.environ.get("MRS_EMAIL_VENDAS", "mrssst@gmail.com").strip(), "checkout_url": os.environ.get("MRS_CHECKOUT_URL", "").strip()})

def curso_publico(request, numero):
    found = next(((n, titulo, horas) for n, titulo, horas in NORMAS if n == numero), None)
    if not found:
        raise Http404("Norma não encontrada no catálogo vigente.")
    n, titulo, horas = found
    icons = {1:"🧭",3:"🚧",4:"🏢",5:"👥",6:"🦺",7:"🩺",8:"🏗️",9:"🔬",10:"⚡",11:"📦",12:"⚙️",13:"♨️",14:"🔥",15:"🌡️",16:"⚠️",17:"🧍",18:"🏗️",19:"💥",20:"⛽",21:"☀️",22:"⛏️",23:"🧯",24:"🚿",25:"♻️",26:"🚸",28:"📋",29:"⚓",30:"🚢",31:"🚜",32:"✚",33:"▧",34:"🛠️",35:"🪜",36:"🥩",37:"🛢️",38:"🧹"}
    modules = {
        1:["Aplicação da NR, direitos, deveres e definições","GRO: identificar perigos, avaliar riscos e planejar controles","PGR: inventário de riscos, plano de ação e acompanhamento","Participação dos trabalhadores e fatores psicossociais"],
        3:["Caracterização de grave e iminente risco","Embargo e interdição: conceitos, alcance e efeitos","Procedimentos de fiscalização e medidas corretivas","Retomada segura da atividade e responsabilidades"],
        4:["Papel do SESMT e campo de atuação","Dimensionamento segundo grau de risco e número de empregados","Composição, registro e atribuições profissionais","Planejamento, acompanhamento e integração com o GRO"],
        5:["Organização e atribuições da CIPA","Identificação de perigos e acompanhamento de medidas","Prevenção do assédio e promoção de ambiente respeitoso","Reuniões, plano de trabalho e registro de ações"],
        6:["Seleção de EPI conforme atividade e risco","CA, responsabilidades e registros","Uso, ajuste, conservação e limitações","Orientação, inspeção e substituição"],
        7:["Objetivos e diretrizes do PCMSO","Relação do programa médico com os riscos ocupacionais","Exames ocupacionais, registros e aptidão","Acompanhamento da saúde e ações de prevenção"],
        8:["Condições de segurança nas edificações","Circulação, pisos, escadas e aberturas","Proteção contra quedas e conservação","Inspeção dos locais e correção de perigos"],
        9:["Agentes físicos, químicos e biológicos no ambiente","Avaliação de exposição e critérios de prevenção","Controles na fonte, no percurso e na organização","Monitoramento e integração com PGR e PCMSO"],
        11:["Riscos no transporte e na movimentação de materiais","Inspeção e operação segura de equipamentos","Armazenamento, empilhamento e circulação de cargas","Capacitação, manutenção e sinalização da área"],
        13:["Classificação e requisitos de caldeiras e vasos de pressão","Instalação, operação e dispositivos de segurança","Inspeções, prontuário, registros e relatórios","Competência, manutenção e resposta a anormalidades"],
        14:["Perigos em operações com fornos","Instalação, acessos e controle de fontes de calor","Manutenção, ventilação e prevenção de queimaduras","Procedimentos operacionais e emergência"],
        15:["Agentes e atividades previstos nos anexos da NR-15","Avaliação técnica de exposições ocupacionais","Medidas de eliminação, redução e controle","Documentação e interface com programas de SST"],
        16:["Atividades e operações perigosas previstas nos anexos","Identificação de áreas e operações de risco","Medidas preventivas, procedimentos e sinalização","Caracterização técnica e registros aplicáveis"],
        10:["Riscos em instalações e serviços com eletricidade","Medidas de controle e desenergização segura","Procedimentos, zonas de risco e documentação","Qualificação, emergência e primeiros socorros"],
        12:["Perigos e apreciação de riscos em máquinas","Sistemas de segurança, proteções e dispositivos","Operação, inspeção, manutenção e bloqueio","Capacitação, registros e resposta a emergências"],
        17:["Avaliação ergonômica preliminar e análise ergonômica","Organização do trabalho e fatores psicossociais","Mobiliário, equipamentos, levantamento e transporte","Medidas de prevenção e acompanhamento"],
        18:["PGR da obra e responsabilidades no canteiro","Proteções coletivas, periferias e aberturas","Instalações temporárias, circulação e equipamentos","Frentes de trabalho, inspeção e planejamento diário"],
        19:["Classificação de explosivos e riscos da atividade","Armazenamento, transporte e controle de acesso","Manuseio, distâncias de segurança e sinalização","Emergência, capacitação e requisitos do local"],
        20:["Classificação de instalações e produtos","Análise de riscos e medidas de prevenção","Controle de fontes de ignição, vazamentos e emergências","Capacitação compatível com atividade e classe"],
        21:["Riscos do trabalho a céu aberto e exposição ambiental","Abrigos, água potável e condições de conforto","Proteção contra intempéries, calor e animais","Organização do trabalho e resposta a emergências"],
        22:["Riscos de mineração por processo e área","Planejamento, circulação e controle de operações","Ventilação, máquinas e condições do ambiente subterrâneo","Comunicação, supervisão e plano de emergência"],
        23:["Prevenção de incêndios e rotas de saída","Sinalização e equipamentos de combate","Plano de emergência e abandono","Orientação e exercícios conforme cenário"],
        24:["Instalações sanitárias e dimensionamento","Vestiários, locais para refeições e conforto","Água potável, higiene e conservação","Inspeção, limpeza e responsabilidades da organização"],
        25:["Identificação de resíduos gerados nos processos","Segregação, acondicionamento e armazenamento","Transporte, destinação e controle de exposição","Prevenção da poluição e interface com procedimentos SST"],
        26:["Cores e identificação de riscos nos locais de trabalho","Rotulagem preventiva de produtos químicos","Sinalização, advertências e comunicação visual","Padronização e manutenção das informações"],
        28:["Inspeção do trabalho e critérios de fiscalização","Enquadramento das infrações por NR e item","Critérios de gradação e penalidades administrativas","Organização de evidências e correção de não conformidades"],
        29:["Riscos em operações portuárias e áreas de cais","Acesso, circulação e movimentação de cargas","Máquinas, equipamentos e operações simultâneas","Emergências, comunicação e organização do trabalho"],
        30:["Aplicação da norma no trabalho aquaviário","Gerenciamento de riscos a bordo e em operação","Condições de trabalho, equipamentos e procedimentos","Emergências, abandono e salvamento"],
        31:["Riscos rurais por atividade, máquina e ambiente","Agrotóxicos: prevenção, orientação e proteção","Máquinas, animais, transporte e instalações rurais","Condições de vivência, emergência e primeiros socorros"],
        32:["Riscos biológicos, químicos e físicos em serviços de saúde","Precauções, barreiras e equipamentos de proteção","Resíduos, limpeza e situações de exposição","Prevenção, acompanhamento e resposta a incidentes"],
        33:["Reconhecer e classificar espaços confinados","Avaliação atmosférica e medidas de controle","Permissão de entrada e trabalho, vigia e supervisor","Equipamentos, emergência e resgate"],
        34:["Riscos em construção, reparação e desmonte naval","Trabalho a quente e controle de atmosferas perigosas","Andaimes, acessos, movimentação e isolamento de áreas","Planejamento de tarefas simultâneas e resposta a emergências"],
        35:["Reconhecimento do trabalho em altura e responsabilidades","Análise de risco, planejamento e permissão quando aplicável","Sistemas de proteção contra quedas e inspeção","Emergência, suspensão e resgate"],
        36:["Riscos do abate e processamento de carnes","Organização do trabalho, ritmo e ergonomia","Máquinas, frio, agentes biológicos e higienização","Pausas, proteção, inspeção e resposta a incidentes"],
        37:["Riscos em plataformas e unidades de petróleo","Gerenciamento de riscos, barreiras e atividades simultâneas","Instalações, áreas classificadas e operação segura","Emergência, evacuação e abandono da unidade"],
        38:["Escopo e perigos nas atividades de limpeza urbana","Planejamento de rotas, equipamentos e sinalização","Coleta, manejo e prevenção de exposições","Comunicação de incidentes e controles"],
    }
    default = [f"Objetivo, campo de aplicação e termos da NR-{n}",f"Identificação dos perigos e riscos em {titulo.lower()}","Responsabilidades, medidas de prevenção e procedimentos","Inspeção, comunicação de riscos e resposta a incidentes"]
    return render(request, "curso_publico.html", {"numero":n,"titulo":titulo,"icone":icons.get(n,"🛡️"),"modulos":modules.get(n,default),"modalidade":modalidade_nr(n),"cenario":SCENARIO_POR_NR.get(n,"industrial"),"equipamentos_nr18":NR18_CURSOS_ESPECIFICOS if n == 18 else [],"whatsapp":whatsapp_comercial(),"email_vendas":os.environ.get("MRS_EMAIL_VENDAS", "mrssst@gmail.com").strip(),"checkout_url":os.environ.get("MRS_CHECKOUT_URL", "").strip(),"mte_url":MTE_NRS_URL})

def contato_vendas(request):
    cursos = [(n, f"NR-{n} — {titulo}") for n,titulo,_ in NORMAS]
    selecionado = request.GET.get("curso", "") or request.GET.get("nr", "")
    if request.method == "POST":
        if request.POST.get("site"):
            return render(request, "contato_sucesso.html")
        nome=request.POST.get("nome","").strip(); email=request.POST.get("email","").strip()
        telefone=request.POST.get("telefone","").strip(); curso=request.POST.get("curso","").strip()
        mensagem=request.POST.get("mensagem","").strip(); consent=request.POST.get("consentimento") == "on"
        if not nome or not email or not telefone or not curso or not consent:
            messages.error(request,"Preencha os campos obrigatórios e autorize o uso dos dados para responder ao seu pedido.")
        else:
            Lead.objects.create(nome=nome[:200],email=email[:254],telefone=telefone[:40],curso=curso[:200],mensagem=mensagem[:3000],consentimento=True)
            return render(request,"contato_sucesso.html")
    return render(request,"contato.html",{"cursos":cursos,"selecionado":selecionado,"equipamentos_nr18":NR18_CURSOS_ESPECIFICOS,"whatsapp":whatsapp_comercial(),"email_vendas":os.environ.get("MRS_EMAIL_VENDAS", "mrssst@gmail.com").strip()})

FORMAS_PAGAMENTO = {"debito": "Débito", "credito": "Crédito", "pix": "Pix", "hotmart": "Hotmart"}
ICONES_NR = ["🛡", "🔎", "🚧", "🏢", "👥", "🦺", "🩺", "🏗", "⚗", "⚡", "📦", "⚙", "♨", "🔥", "🌡", "⚠", "🧍", "🏗", "💥", "⛽", "☀", "⛏", "🧯", "🚿", "♻", "🚸", "📄", "⚖", "⚓", "🚢", "🚜", "✚", "▧", "🛠", "🪜", "🥩", "🛢", "🧹"]

def cursos_com_icones(cursos):
    for curso in cursos:
        try: number = int(curso["id"])
        except (KeyError, ValueError): number = 1
        curso["icone"] = ICONES_NR[number - 1] if 1 <= number <= len(ICONES_NR) else "▣"
        curso["revogada"] = "REVOGADA" in curso.get("titulo", "").upper()
    return cursos

def data_formatada(value):
    try:
        return date.fromisoformat(str(value)).strftime("%d/%m/%Y")
    except (TypeError, ValueError):
        return value or "—"

@admin_required
def dashboard(request):
    alunos, cursos, matriculas = storage.alunos_ler(), storage.cursos_ler(), storage.matriculas_ler()
    cursos = cursos_com_icones(cursos)
    aluno_por_id = {str(a["id"]): a for a in alunos}
    curso_por_id = {str(c["id"]): c for c in cursos}
    vinculadas = []
    por_curso = {str(c["id"]): 0 for c in cursos}
    for m in matriculas:
        aluno, curso = aluno_por_id.get(str(m.get("aluno_id"))), curso_por_id.get(str(m.get("curso_id")))
        vinculadas.append({**m, "aluno_nome": aluno["nome"] if aluno else "Aluno removido",
                           "data_exibicao": data_formatada(m.get("data_matricula")),
                           "curso_titulo": curso["titulo"] if curso else "Curso removido"})
        if curso:
            por_curso[str(curso["id"])] += 1
    cursos_rankeados = sorted(cursos, key=lambda c: por_curso[str(c["id"])], reverse=True)[:10]
    labels = [c["titulo"] for c in cursos_rankeados]
    values = [por_curso[str(c["id"])] for c in cursos_rankeados]
    recentes = sorted(vinculadas, key=lambda item: item.get("data_matricula", ""), reverse=True)[:6]
    today = date.today()
    last_seven = [today - timedelta(days=offset) for offset in range(6, -1, -1)]
    week_counts = {day.isoformat(): 0 for day in last_seven}
    for matricula in matriculas:
        if matricula.get("data_matricula") in week_counts:
            week_counts[matricula["data_matricula"]] += 1
    carga_total = sum(int(c.get("carga_horaria", 0) or 0) for c in cursos)
    pagamentos = {key: sum(1 for m in matriculas if m.get("forma_pagamento", "pix") == key) for key in FORMAS_PAGAMENTO}
    certificados_total = sum(1 for m in matriculas if m.get("situacao") == "concluida")
    context = {"alunos_total": len(alunos), "cursos_total": len(cursos), "matriculas_total": len(matriculas),
               "alunos_matriculados": len({str(m.get("aluno_id")) for m in matriculas}),
               "carga_total": carga_total,
               "media_matriculas": round(len(matriculas) / len(cursos), 1) if cursos else 0,
               "certificados_total": certificados_total,
               "cursos_catalogo": cursos,
               "pagamento_labels": json.dumps(list(FORMAS_PAGAMENTO.values()), ensure_ascii=False),
               "pagamento_values": json.dumps(list(pagamentos.values())),
               "semana_datas": [day.strftime("%d/%m") for day in last_seven],
               "recentes": recentes, "grafico_labels": json.dumps(labels, ensure_ascii=False),
               "grafico_values": json.dumps(values), "semana_labels": json.dumps([day.strftime("%a") for day in last_seven]),
               "semana_values": json.dumps([week_counts[day.isoformat()] for day in last_seven])}
    return render(request, "dashboard.html", context)

@admin_required
def painel_leads(request):
    return render(request, "painel_leads.html", {"leads": Lead.objects.order_by("-criado_em")[:250]})

@admin_required
def alunos(request):
    rows = storage.alunos_ler()
    for aluno in rows:
        aluno["nascimento_exibicao"] = data_formatada(aluno.get("data_nascimento"))
    return render(request, "alunos.html", {"alunos": rows})

@admin_required
def aluno_form(request, item_id=None):
    rows = storage.alunos_ler()
    aluno = storage.localizar(rows, item_id) if item_id else None
    if item_id and not aluno:
        messages.error(request, "Aluno não encontrado."); return redirect("alunos")
    if request.method == "POST":
        nome, email = request.POST.get("nome", "").strip(), request.POST.get("email", "").strip()
        telefone = request.POST.get("telefone", "").strip()
        endereco = request.POST.get("endereco", "").strip()
        bairro = request.POST.get("bairro", "").strip()
        cidade = request.POST.get("cidade", "").strip()
        data_nascimento = request.POST.get("data_nascimento", "").strip()
        funcao = request.POST.get("funcao", "").strip()
        if not nome or not email:
            messages.error(request, "Nome e e-mail são obrigatórios.")
        elif any(a.get("email", "").lower() == email.lower() and str(a.get("id")) != str(item_id or "") for a in rows):
            messages.error(request, "Este e-mail já está cadastrado.")
        else:
            with storage.LOCK:
                if aluno:
                    aluno.update(nome=nome, email=email, telefone=telefone, endereco=endereco, bairro=bairro,
                                 cidade=cidade, data_nascimento=data_nascimento, funcao=funcao)
                else:
                    rows.append({"id": storage.proximo_id(rows), "nome": nome, "email": email, "telefone": telefone,
                                 "endereco": endereco, "bairro": bairro, "cidade": cidade,
                                 "data_nascimento": data_nascimento, "funcao": funcao})
                storage.alunos_gravar(rows)
            messages.success(request, "Aluno salvo com sucesso."); return redirect("alunos")
    return render(request, "form.html", {"tipo": "aluno", "item": aluno, "titulo": "Editar aluno" if aluno else "Novo aluno"})

def aluno_novo(request): return aluno_form(request)
def aluno_editar(request, item_id): return aluno_form(request, item_id)

@require_POST
@admin_required
def aluno_excluir(request, item_id):
    rows = storage.alunos_ler()
    if any(str(m.get("aluno_id")) == str(item_id) for m in storage.matriculas_ler()):
        messages.error(request, "Remova as matrículas deste aluno antes de excluir.")
    else:
        storage.alunos_gravar([a for a in rows if str(a.get("id")) != str(item_id)])
        messages.success(request, "Aluno excluído.")
    return redirect("alunos")

@admin_required
def cursos(request):
    rows = cursos_com_icones(storage.cursos_ler())
    return render(request, "cursos.html", {"cursos": rows, "carga_total": sum(int(c.get("carga_horaria", 0) or 0) for c in rows),
                   "nrs_ativas": sum(1 for c in rows if not c["revogada"])})

@admin_required
def curso_form(request, item_id=None):
    rows = storage.cursos_ler()
    curso = storage.localizar(rows, item_id) if item_id else None
    if item_id and not curso:
        messages.error(request, "Curso não encontrado."); return redirect("cursos")
    if request.method == "POST":
        titulo = request.POST.get("titulo", "").strip()
        try: horas = int(request.POST.get("carga_horaria", "0"))
        except ValueError: horas = 0
        if not titulo or horas < 1:
            messages.error(request, "Informe título e carga horária maior que zero.")
        else:
            with storage.LOCK:
                if curso: curso.update(titulo=titulo, carga_horaria=str(horas))
                else: rows.append({"id": str(storage.proximo_id(rows)), "titulo": titulo, "carga_horaria": str(horas)})
                storage.cursos_gravar(rows)
            messages.success(request, "Curso salvo com sucesso."); return redirect("cursos")
    return render(request, "form.html", {"tipo": "curso", "item": curso, "titulo": "Editar curso" if curso else "Novo curso"})

def curso_novo(request): return curso_form(request)
def curso_editar(request, item_id): return curso_form(request, item_id)

@require_POST
@admin_required
def curso_excluir(request, item_id):
    rows = storage.cursos_ler()
    if any(str(m.get("curso_id")) == str(item_id) for m in storage.matriculas_ler()):
        messages.error(request, "Remova as matrículas deste curso antes de excluir.")
    else:
        storage.cursos_gravar([c for c in rows if str(c.get("id")) != str(item_id)])
        messages.success(request, "Curso excluído.")
    return redirect("cursos")

@admin_required
def matriculas(request):
    alunos = {str(a["id"]): a for a in storage.alunos_ler()}
    cursos = {str(c["id"]): c for c in storage.cursos_ler()}
    rows = []
    for m in storage.matriculas_ler():
        aluno, curso = alunos.get(str(m.get("aluno_id"))), cursos.get(str(m.get("curso_id")))
        rows.append({**m, "aluno_nome": aluno["nome"] if aluno else "Aluno removido", "aluno_email": aluno["email"] if aluno else "",
                     "data_exibicao": data_formatada(m.get("data_matricula")),
                     "situacao_label": "Concluída" if m.get("situacao") == "concluida" else "Em andamento",
                     "pagamento_label": FORMAS_PAGAMENTO.get(m.get("forma_pagamento", ""), "Não informado"),
                     "curso_titulo": curso["titulo"] if curso else "Curso removido"})
    return render(request, "matriculas.html", {"matriculas": rows,
                   "certificados_total": sum(1 for m in rows if m.get("situacao") == "concluida")})

@admin_required
def matricula_form(request, item_id=None):
    rows, alunos, cursos = storage.matriculas_ler(), storage.alunos_ler(), storage.cursos_ler()
    cursos_ativos = [c for c in cursos if "REVOGADA" not in c.get("titulo", "").upper()]
    item = storage.localizar(rows, item_id) if item_id else None
    if item_id and not item:
        messages.error(request, "Matrícula não encontrada."); return redirect("matriculas")
    if request.method == "POST":
        aluno_id, curso_id = request.POST.get("aluno_id", ""), request.POST.get("curso_id", "")
        forma_pagamento = request.POST.get("forma_pagamento", "")
        situacao = request.POST.get("situacao", "em_andamento")
        curso_selecionado = storage.localizar(cursos_ativos, curso_id)
        if not storage.localizar(alunos, aluno_id) or not storage.localizar(cursos, curso_id):
            messages.error(request, "Selecione um aluno e curso válidos.")
        elif not curso_selecionado:
            messages.error(request, "Cursos de NRs revogadas não aceitam novas matrículas.")
        elif forma_pagamento not in FORMAS_PAGAMENTO or situacao not in ("em_andamento", "concluida"):
            messages.error(request, "Selecione uma forma de pagamento e situação válidas.")
        elif any(str(m.get("aluno_id")) == aluno_id and str(m.get("curso_id")) == curso_id and str(m.get("id")) != str(item_id or "") for m in rows):
            messages.error(request, "Este aluno já está matriculado neste curso.")
        else:
            with storage.LOCK:
                if item:
                    item.update(aluno_id=int(aluno_id), curso_id=int(curso_id), forma_pagamento=forma_pagamento, situacao=situacao)
                else:
                    item = {"id": storage.proximo_id(rows), "aluno_id": int(aluno_id), "curso_id": int(curso_id),
                            "data_matricula": date.today().isoformat(), "forma_pagamento": forma_pagamento, "situacao": situacao}
                    rows.append(item)
                if situacao == "concluida":
                    item["data_conclusao"] = item.get("data_conclusao") or date.today().isoformat()
                else:
                    item.pop("data_conclusao", None)
                storage.matriculas_gravar(rows)
            messages.success(request, "Matrícula salva com sucesso."); return redirect("matriculas")
    return render(request, "form.html", {"tipo": "matricula", "item": item, "titulo": "Editar matrícula" if item else "Nova matrícula",
                  "alunos": alunos, "cursos": cursos_ativos, "formas_pagamento": FORMAS_PAGAMENTO.items()})

def matricula_nova(request): return matricula_form(request)
def matricula_editar(request, item_id): return matricula_form(request, item_id)

@require_POST
@admin_required
def matricula_excluir(request, item_id):
    storage.matriculas_gravar([m for m in storage.matriculas_ler() if str(m.get("id")) != str(item_id)])
    messages.success(request, "Matrícula excluída.")
    return redirect("matriculas")

@admin_required
def certificado(request, item_id):
    matricula = storage.localizar(storage.matriculas_ler(), item_id)
    if not matricula:
        raise Http404("Matrícula não encontrada.")
    if matricula.get("situacao") != "concluida":
        messages.error(request, "O certificado fica disponível quando a matrícula estiver concluída.")
        return redirect("matriculas")
    alunos = {str(a["id"]): a for a in storage.alunos_ler()}
    cursos = {str(c["id"]): c for c in storage.cursos_ler()}
    aluno, curso = alunos.get(str(matricula.get("aluno_id"))), cursos.get(str(matricula.get("curso_id")))
    if not aluno or not curso:
        raise Http404("Aluno ou curso não encontrado.")
    return render(request, "certificado.html", {"matricula": matricula, "aluno": aluno, "curso": curso,
                   "numero": f"MRS-{date.today().year}-{int(matricula['id']):05d}",
                   "data_conclusao": data_formatada(matricula.get("data_conclusao", matricula.get("data_matricula")))})

@admin_required
def importar_alunos(request):
    if request.method != "POST" or "arquivo" not in request.FILES:
        messages.error(request, "Selecione um arquivo JSON."); return redirect("alunos")
    try:
        data = json.loads(request.FILES["arquivo"].read().decode("utf-8-sig"))
        if not isinstance(data, list): raise ValueError("O JSON precisa conter uma lista.")
        rows = []
        for i, row in enumerate(data, 1):
            if not isinstance(row, dict) or not row.get("nome") or not row.get("email"): raise ValueError(f"Registro {i}: nome e e-mail são obrigatórios.")
            rows.append({"id": i, "nome": str(row["nome"]).strip(), "email": str(row["email"]).strip(),
                         "telefone": str(row.get("telefone", "")).strip(), "endereco": str(row.get("endereco", "")).strip(),
                         "bairro": str(row.get("bairro", "")).strip(), "cidade": str(row.get("cidade", "")).strip(),
                         "data_nascimento": str(row.get("data_nascimento", "")).strip(), "funcao": str(row.get("funcao", "")).strip()})
        with storage.LOCK: storage.alunos_gravar(rows)
        messages.success(request, f"{len(rows)} alunos importados.")
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as error: messages.error(request, f"Arquivo inválido: {error}")
    return redirect("alunos")

@admin_required
def importar_cursos(request):
    if request.method != "POST" or "arquivo" not in request.FILES:
        messages.error(request, "Selecione um arquivo CSV."); return redirect("cursos")
    try:
        text = request.FILES["arquivo"].read().decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames or not {"titulo", "carga_horaria"}.issubset(reader.fieldnames): raise ValueError("O CSV precisa conter titulo e carga_horaria.")
        rows = []
        for i, row in enumerate(reader, 1):
            titulo, horas = str(row.get("titulo", "")).strip(), int(row.get("carga_horaria", "0"))
            if not titulo or horas < 1: raise ValueError(f"Linha {i+1}: dados inválidos.")
            rows.append({"id": str(i), "titulo": titulo, "carga_horaria": str(horas)})
        with storage.LOCK: storage.cursos_gravar(rows)
        messages.success(request, f"{len(rows)} cursos importados.")
    except (UnicodeDecodeError, csv.Error, ValueError) as error: messages.error(request, f"Arquivo inválido: {error}")
    return redirect("cursos")

@admin_required
def importar_matriculas(request):
    if request.method != "POST" or "arquivo" not in request.FILES:
        messages.error(request, "Selecione um arquivo JSON."); return redirect("matriculas")
    if storage.matriculas_ler():
        messages.error(request, "O banco já tem matrículas. A importação foi cancelada para evitar sobrescrita.")
        return redirect("matriculas")
    try:
        data = json.loads(request.FILES["arquivo"].read().decode("utf-8-sig"))
        if not isinstance(data, list): raise ValueError("O JSON precisa conter uma lista.")
        alunos_ids = {str(row["id"]) for row in storage.alunos_ler()}
        cursos_ids = {str(row["id"]) for row in storage.cursos_ler()}
        rows = []
        for i, row in enumerate(data, 1):
            if not isinstance(row, dict): raise ValueError(f"Registro {i}: formato inválido.")
            aluno_id, curso_id = str(row.get("aluno_id", "")), str(row.get("curso_id", ""))
            if aluno_id not in alunos_ids or curso_id not in cursos_ids:
                raise ValueError(f"Registro {i}: aluno ou curso não encontrado.")
            situacao = str(row.get("situacao", "em_andamento"))
            pagamento = str(row.get("forma_pagamento", "pix"))
            if situacao not in ("em_andamento", "concluida") or pagamento not in FORMAS_PAGAMENTO:
                raise ValueError(f"Registro {i}: situação ou forma de pagamento inválida.")
            rows.append({"id": int(row.get("id") or i), "aluno_id": int(aluno_id), "curso_id": int(curso_id),
                         "data_matricula": str(row.get("data_matricula", "")).strip(),
                         "forma_pagamento": pagamento, "situacao": situacao,
                         "data_conclusao": str(row.get("data_conclusao", "")).strip()})
        with storage.LOCK: storage.matriculas_gravar(rows)
        messages.success(request, f"{len(rows)} matrículas importadas.")
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as error:
        messages.error(request, f"Arquivo inválido: {error}")
    return redirect("matriculas")

@admin_required
def exportar(request, tipo):
    if tipo == "alunos":
        content, name, mime = json.dumps(storage.alunos_ler(), ensure_ascii=False, indent=2), "alunos.json", "application/json"
    elif tipo == "matriculas":
        alunos = {str(a["id"]): a for a in storage.alunos_ler()}; cursos = {str(c["id"]): c for c in storage.cursos_ler()}
        linked = [{**m, "aluno": alunos.get(str(m.get("aluno_id"))), "curso": cursos.get(str(m.get("curso_id")))} for m in storage.matriculas_ler()]
        content, name, mime = json.dumps(linked, ensure_ascii=False, indent=2), "matriculas.json", "application/json"
    elif tipo == "cursos":
        output = io.StringIO(newline=""); writer = csv.DictWriter(output, fieldnames=["id", "titulo", "carga_horaria"]); writer.writeheader(); writer.writerows(storage.cursos_ler())
        content, name, mime = output.getvalue(), "cursos.csv", "text/csv; charset=utf-8"
    else:
        return HttpResponse("Tipo inválido", status=404)
    response = HttpResponse(content, content_type=mime); response["Content-Disposition"] = f'attachment; filename="{name}"'; return response
