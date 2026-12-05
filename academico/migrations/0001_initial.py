from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Aluno",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(max_length=200)),
                ("email", models.EmailField(db_index=True, max_length=254)),
                ("telefone", models.CharField(blank=True, max_length=50)),
                ("endereco", models.CharField(blank=True, max_length=250)),
                ("bairro", models.CharField(blank=True, max_length=120)),
                ("cidade", models.CharField(blank=True, max_length=120)),
                ("data_nascimento", models.CharField(blank=True, max_length=20)),
                ("funcao", models.CharField(blank=True, max_length=150)),
            ],
        ),
        migrations.CreateModel(
            name="Curso",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("titulo", models.CharField(max_length=250)),
                ("carga_horaria", models.PositiveIntegerField(default=0)),
            ],
        ),
        migrations.CreateModel(
            name="Matricula",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("aluno_id", models.PositiveIntegerField(db_index=True)),
                ("curso_id", models.PositiveIntegerField(db_index=True)),
                ("data_matricula", models.CharField(blank=True, max_length=20)),
                ("forma_pagamento", models.CharField(blank=True, max_length=30)),
                ("situacao", models.CharField(default="em_andamento", max_length=30)),
                ("data_conclusao", models.CharField(blank=True, max_length=20)),
            ],
        ),
    ]
