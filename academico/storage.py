"""Keep the application's existing list-based interface over Django's database."""
from threading import RLock

from django.db import transaction

from .models import Aluno, Curso, Matricula

LOCK = RLock()


def _rows(model, fields):
    return list(model.objects.order_by("id").values("id", *fields))


def alunos_ler():
    return _rows(Aluno, ("nome", "email", "telefone", "endereco", "bairro", "cidade", "data_nascimento", "funcao"))


def alunos_gravar(rows):
    fields = ("nome", "email", "telefone", "endereco", "bairro", "cidade", "data_nascimento", "funcao")
    with transaction.atomic():
        Aluno.objects.all().delete()
        Aluno.objects.bulk_create([Aluno(id=int(row.get("id") or 0) or None, **{key: str(row.get(key, "") or "") for key in fields}) for row in rows])


def cursos_ler():
    return _rows(Curso, ("titulo", "carga_horaria"))


def cursos_gravar(rows):
    with transaction.atomic():
        Curso.objects.all().delete()
        Curso.objects.bulk_create([Curso(id=int(row.get("id") or 0) or None, titulo=str(row.get("titulo", "")), carga_horaria=int(row.get("carga_horaria") or 0)) for row in rows])


def matriculas_ler():
    return _rows(Matricula, ("aluno_id", "curso_id", "data_matricula", "forma_pagamento", "situacao", "data_conclusao"))


def matriculas_gravar(rows):
    fields = ("aluno_id", "curso_id", "data_matricula", "forma_pagamento", "situacao", "data_conclusao")
    with transaction.atomic():
        Matricula.objects.all().delete()
        Matricula.objects.bulk_create([
            Matricula(id=int(row.get("id") or 0) or None, **{
                key: (int(row.get(key) or 0) if key in ("aluno_id", "curso_id") else str(row.get(key, "") or ""))
                for key in fields
            }) for row in rows
        ])


def proximo_id(rows):
    return max((int(row.get("id", 0)) for row in rows), default=0) + 1


def localizar(rows, item_id):
    return next((row for row in rows if str(row.get("id")) == str(item_id)), None)
