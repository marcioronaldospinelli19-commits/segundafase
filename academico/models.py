from django.db import models


class Aluno(models.Model):
    nome = models.CharField(max_length=200)
    email = models.EmailField(max_length=254, db_index=True)
    telefone = models.CharField(max_length=50, blank=True)
    endereco = models.CharField(max_length=250, blank=True)
    bairro = models.CharField(max_length=120, blank=True)
    cidade = models.CharField(max_length=120, blank=True)
    data_nascimento = models.CharField(max_length=20, blank=True)
    funcao = models.CharField(max_length=150, blank=True)


class Curso(models.Model):
    titulo = models.CharField(max_length=250)
    carga_horaria = models.PositiveIntegerField(default=0)


class Matricula(models.Model):
    aluno_id = models.PositiveIntegerField(db_index=True)
    curso_id = models.PositiveIntegerField(db_index=True)
    data_matricula = models.CharField(max_length=20, blank=True)
    forma_pagamento = models.CharField(max_length=30, blank=True)
    situacao = models.CharField(max_length=30, default="em_andamento")
    data_conclusao = models.CharField(max_length=20, blank=True)


class Lead(models.Model):
    nome = models.CharField(max_length=200)
    email = models.EmailField(max_length=254)
    telefone = models.CharField(max_length=40)
    curso = models.CharField(max_length=200)
    mensagem = models.TextField(blank=True)
    consentimento = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)
