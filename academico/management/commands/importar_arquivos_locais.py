import csv
import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from academico import storage


class Command(BaseCommand):
    help = "Importa os arquivos antigos da pasta data/ para o banco configurado."

    def handle(self, *args, **options):
        if storage.alunos_ler() or storage.cursos_ler() or storage.matriculas_ler():
            raise CommandError("O banco já contém dados. A importação foi cancelada para evitar sobrescrita.")

        data_dir = Path(__file__).resolve().parents[3] / "data"
        datasets = {}
        try:
            for name in ("alunos", "matriculas"):
                path = data_dir / f"{name}.json"
                datasets[name] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
            courses_path = data_dir / "cursos.csv"
            if courses_path.exists():
                with courses_path.open(newline="", encoding="utf-8-sig") as source:
                    datasets["cursos"] = list(csv.DictReader(source))
            else:
                datasets["cursos"] = []
        except (OSError, json.JSONDecodeError, csv.Error) as error:
            raise CommandError(f"Não foi possível ler os arquivos em {data_dir}: {error}") from error

        storage.alunos_gravar(datasets["alunos"])
        storage.cursos_gravar(datasets["cursos"])
        storage.matriculas_gravar(datasets["matriculas"])
        self.stdout.write(self.style.SUCCESS(
            "Importação concluída: "
            f"{len(datasets['alunos'])} alunos, {len(datasets['cursos'])} cursos e "
            f"{len(datasets['matriculas'])} matrículas."
        ))
