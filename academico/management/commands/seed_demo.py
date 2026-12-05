from datetime import date, timedelta

from django.core.management.base import BaseCommand

from academico import storage
from academico.nrs import CURSOS_DEMO


class Command(BaseCommand):
    help = "Cria um conjunto demonstrativo de alunos, cursos de NRs e matrículas múltiplas."

    def handle(self, *args, **options):
        with storage.LOCK:
            if storage.alunos_ler() or storage.cursos_ler() or storage.matriculas_ler():
                self.stdout.write(self.style.WARNING("Já há dados nos arquivos. Nenhum arquivo foi alterado."))
                return

            first_names = ["Ana", "Bruno", "Carla", "Diego", "Elisa", "Felipe", "Giovana", "Henrique", "Isabela", "João",
                           "Karen", "Lucas", "Mariana", "Nicolas", "Olivia", "Paulo", "Quezia", "Rafael", "Sofia", "Thiago",
                           "Ursula", "Victor", "Wesley", "Yasmin", "Zeca", "Alice", "Bento", "Camila", "Daniel", "Eduarda",
                           "Fabio", "Gabriela", "Heitor", "Iara", "José", "Larissa", "Mateus", "Nina", "Otavio", "Priscila",
                           "Renato", "Samara", "Tales", "Valentina", "William", "Aline", "Caio", "Debora", "Enzo", "Fernanda"]
            last_names = ["Silva", "Santos", "Oliveira", "Souza", "Lima", "Costa", "Pereira", "Rodrigues", "Almeida", "Nascimento"]
            cities = ["São Paulo", "Campinas", "Santos", "Sorocaba", "Jundiaí"]
            neighborhoods = ["Centro", "Jardim América", "Vila Nova", "Parque Verde", "Bela Vista", "Jardim das Flores", "Vila Industrial", "Santa Clara"]
            functions = ["Eletricista", "Técnica de segurança", "Operador de máquinas", "Auxiliar de manutenção",
                         "Encarregada de obras", "Almoxarife", "Mecânico industrial", "Supervisora de produção",
                         "Técnico de enfermagem", "Motorista", "Operador de empilhadeira", "Assistente administrativo"]
            students = []
            for i, first in enumerate(first_names, start=1):
                last = last_names[(i * 3) % len(last_names)]
                city = cities[(i - 1) % len(cities)]
                students.append({
                    "id": i,
                    "nome": f"{first} {last}",
                    "email": f"aluno{i:02d}@exemplo.com",
                    "telefone": f"(11) 90000-{i:04d}",
                    "endereco": f"Rua Exemplo, {100 + i}",
                    "bairro": neighborhoods[(i - 1) % len(neighborhoods)],
                    "cidade": city,
                    "data_nascimento": date(1975 + (i % 30), 1 + (i * 5) % 12, 1 + (i * 7) % 27).isoformat(),
                    "funcao": functions[(i - 1) % len(functions)],
                })

            courses = CURSOS_DEMO
            enrollments = []
            today = date.today()
            active_course_ids = [5, 6, 10, 12, 18, 20, 33, 35]
            methods = ["debito", "credito", "pix", "hotmart"]
            for student in students:
                sid = student["id"]
                course_ids = sorted({active_course_ids[(sid - 1) % 8], active_course_ids[sid % 8], active_course_ids[(sid + 2) % 8]})
                if sid % 3 == 0:
                    course_ids = sorted(set(course_ids + [active_course_ids[(sid + 4) % 8]]))
                for course_id in course_ids:
                    enrolled_on = today - timedelta(days=(sid + course_id) % 7)
                    enrollment_id = len(enrollments) + 1
                    situation = "concluida" if enrollment_id % 4 == 0 else "em_andamento"
                    enrollments.append({
                        "id": enrollment_id,
                        "aluno_id": sid,
                        "curso_id": course_id,
                        "data_matricula": enrolled_on.isoformat(),
                        "forma_pagamento": methods[(enrollment_id - 1) % len(methods)],
                        "situacao": situation,
                        **({"data_conclusao": enrolled_on.isoformat()} if situation == "concluida" else {}),
                    })

            storage.alunos_gravar(students)
            storage.cursos_gravar(courses)
            storage.matriculas_gravar(enrollments)
        self.stdout.write(self.style.SUCCESS(
            f"Dados demonstrativos criados: {len(students)} alunos, {len(courses)} cursos e {len(enrollments)} matrículas."
        ))
