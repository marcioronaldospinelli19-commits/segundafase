# MRS Engenharia e Segurança do Trabalho

Portal comercial de cursos e consultoria em Segurança e Saúde no Trabalho, com Django, HTML, CSS e JavaScript. A página pública apresenta as 36 NRs vigentes no catálogo, páginas de curso por NR, demonstrações animadas, pedidos comerciais e uma seção de pagamento. O painel administrativo com alunos, cursos e matrículas é protegido por sessão.

## Estrutura

```text
marcioponte/
├── manage.py
├── requirements.txt
├── config/                 # configurações e rotas Django
├── academico/              # CRUD, importação/exportação e armazenamento
├── templates/              # dashboard e telas de cadastro
├── static/styles.css       # identidade visual do painel
├── static/sales.css        # identidade visual do portal e avatar animado
├── static/mrs-logo.jpg    # foto do mascote ao lado do nome da empresa
└── data/                   # arquivos locais, ignorados pelo Git
```

## Como executar

Requer Python 3.10 ou superior.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py runserver
```

Execute `python manage.py migrate` antes de iniciar. Abra http://127.0.0.1:8000. A interface usa Bootstrap 5 e Chart.js por CDN.

## Publicação com GitHub, Vercel e Supabase

O Vercel reconhece projetos Django e publica os arquivos estáticos. O `vercel.json` executa as migrações do banco e coleta os arquivos estáticos durante cada publicação.

1. Envie o código ao GitHub. A pasta `data/` e o banco local `db.sqlite3` são ignorados pelo Git para evitar publicar dados pessoais.
2. No Supabase, crie um projeto e abra **Connect → ORMs → Django** (ou **Connect → Connection string → URI**). Copie a URL PostgreSQL do **Session pooler** se a hospedagem estiver em serverless. Use essa URL como `DATABASE_URL`; não publique nem compartilhe a senha do banco.
3. Na Vercel, importe o repositório GitHub e configure as variáveis privadas `DATABASE_URL`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=false`, `DJANGO_ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS`. Inclua o domínio do site em `DJANGO_ALLOWED_HOSTS` e a origem completa (começando com `https://`) em `CSRF_TRUSTED_ORIGINS`. O app decodifica credenciais escapadas na URL e exige SSL para PostgreSQL.
4. Configure também `MRS_ADMIN_USER` e `MRS_ADMIN_PASSWORD` como variáveis privadas da Vercel para habilitar o painel em `/painel/`. Sem elas, a área de cadastros permanece bloqueada.
5. Para os canais comerciais, configure `MRS_WHATSAPP` (código do país + DDD + número, sem sinais), `MRS_EMAIL_VENDAS` e, quando tiver o checkout, `MRS_CHECKOUT_URL` (URL HTTPS). Até lá, o formulário de contato recebe pedidos de orçamento; eles aparecem em Painel → Pedidos comerciais.
6. A cada publicação, o comando definido em `vercel.json` aplica as migrações do Django e coleta os arquivos estáticos. Depois da primeira publicação, confira os logs da Vercel e o status das migrações.
7. Para transferir os dados locais depois, use as opções de importação autenticadas no painel. Importe alunos e cursos antes das matrículas, para manter os vínculos. Cada importação substitui todos os registros daquela categoria.

Gere `DJANGO_SECRET_KEY` com `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`. Guarde segredos apenas nas variáveis de ambiente.

## Dados e recursos

- `data/alunos.json`: lista com `id`, `nome`, `email`, `telefone`.
- `data/cursos.csv`: colunas `id`, `titulo`, `carga_horaria`.
- `data/matriculas.json`: lista com `id`, `aluno_id`, `curso_id`, `data_matricula`.
- CRUD de alunos, cursos e matrículas; matrículas exibem os nomes vinculados.
- Alunos incluem telefone, endereço, bairro, cidade, data de nascimento e função. Cada aluno pode ter matrículas em vários cursos.
- Catálogo visual das 36 NRs vigentes listadas pelo MTE, com pictogramas por atividade.
- Página comercial própria para cada NR vigente, módulos de aprendizagem individualizados, avatar masculino animado e narração pelo mecanismo de voz disponível no navegador.
- Formulário de contato comercial grava pedidos no PostgreSQL; os pedidos ficam visíveis apenas na área administrativa autenticada.
- Links para pagamento passam pelo checkout HTTPS fornecido pela empresa; o site não captura nem armazena dados de cartão.
- O conteúdo de curso é uma trilha didática inicial e deve ser conferido pelo responsável técnico com a redação vigente, anexos, carga horária e público aplicáveis antes de comercializar a capacitação como curso regulamentar.
- Para popular uma instalação vazia com 50 alunos fictícios, catálogo de NRs e matrículas múltiplas, execute `python manage.py seed_demo`.
- Matrículas registram débito, crédito, Pix ou Hotmart; o sistema registra a modalidade selecionada e não processa cobranças.
- Matrículas concluídas podem gerar certificado para impressão ou salvamento em PDF. O documento é um modelo e não substitui as exigências/evidências de cada capacitação.
- Cargas horárias no conjunto demonstrativo são apenas exemplos para alimentar os gráficos, não comprovam conformidade de treinamento.
- Importação substitui os registros da categoria selecionada; exportação baixa os arquivos. A exportação de matrículas inclui aluno e curso vinculados.
- Cadastros com matrículas ativas não podem ser excluídos até que os vínculos sejam removidos.

O projeto usa SQLite local por padrão e PostgreSQL do Supabase quando `DATABASE_URL` está definido. No Vercel, configure a URL do Session pooler do Supabase como variável protegida.

A identidade visual exibe o mascote MRS ao lado do nome da empresa, sem usar foto como marca d'água.
