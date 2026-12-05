from django.urls import path
from academico import views

urlpatterns = [
    path("", views.home, name="home"),
    path("nr/<int:numero>/", views.curso_publico, name="curso_publico"),
    path("contato/", views.contato_vendas, name="contato_vendas"),
    path("painel/entrar/", views.painel_login, name="painel_login"),
    path("painel/sair/", views.painel_logout, name="painel_logout"),
    path("painel/", views.dashboard, name="dashboard"),
    path("painel/pedidos/", views.painel_leads, name="painel_leads"),
    path("alunos/", views.alunos, name="alunos"),
    path("alunos/novo/", views.aluno_novo, name="aluno_novo"),
    path("alunos/<int:item_id>/editar/", views.aluno_editar, name="aluno_editar"),
    path("alunos/<int:item_id>/excluir/", views.aluno_excluir, name="aluno_excluir"),
    path("cursos/", views.cursos, name="cursos"),
    path("cursos/novo/", views.curso_novo, name="curso_novo"),
    path("cursos/<int:item_id>/editar/", views.curso_editar, name="curso_editar"),
    path("cursos/<int:item_id>/excluir/", views.curso_excluir, name="curso_excluir"),
    path("matriculas/", views.matriculas, name="matriculas"),
    path("matriculas/nova/", views.matricula_nova, name="matricula_nova"),
    path("matriculas/<int:item_id>/editar/", views.matricula_editar, name="matricula_editar"),
    path("matriculas/<int:item_id>/excluir/", views.matricula_excluir, name="matricula_excluir"),
    path("matriculas/<int:item_id>/certificado/", views.certificado, name="certificado"),
    path("importar/alunos/", views.importar_alunos, name="importar_alunos"),
    path("importar/cursos/", views.importar_cursos, name="importar_cursos"),
    path("importar/matriculas/", views.importar_matriculas, name="importar_matriculas"),
    path("exportar/<str:tipo>/", views.exportar, name="exportar"),
]
