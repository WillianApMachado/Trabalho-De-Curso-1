from django.db import models


class Anomalia(models.Model):
    id_anomalia = models.AutoField(primary_key=True)
    id_coleta = models.ForeignKey('Coleta', models.DO_NOTHING, db_column='id_coleta')
    tipo = models.CharField(max_length=50)
    score_anomalia = models.DecimalField(max_digits=6, decimal_places=4)
    algoritmo_usado = models.CharField(max_length=30)
    detectado_em = models.DateTimeField()
    validado = models.BooleanField()
    validado_por = models.ForeignKey('Usuario', models.DO_NOTHING, db_column='validado_por', blank=True, null=True)
    validado_em = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'anomalia'


class Coleta(models.Model):
    id_coleta = models.AutoField(primary_key=True)
    id_veiculo = models.ForeignKey('Veiculo', models.DO_NOTHING, db_column='id_veiculo')
    id_rota = models.ForeignKey('Rota', models.DO_NOTHING, db_column='id_rota')
    data_inicio = models.DateTimeField()
    data_fim = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=20)
    peso_total_kg = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    criado_em = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'coleta'


class Empresa(models.Model):
    id_empresa = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=150)
    cnpj = models.CharField(unique=True, max_length=18)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    email = models.CharField(unique=True, max_length=150)
    ativo = models.BooleanField()
    criado_em = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'empresa'


class Ico(models.Model):
    id_ico = models.AutoField(primary_key=True)
    bairro = models.CharField(max_length=150)
    periodo_referencia = models.CharField(max_length=10)
    total_coletas = models.IntegerField()
    coletas_conformes = models.IntegerField()
    valor_ico = models.DecimalField(max_digits=5, decimal_places=2)
    gerado_em = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ico'
        unique_together = (('bairro', 'periodo_referencia'),)


class Ocorrencia(models.Model):
    id_ocorrencia = models.AutoField(primary_key=True)
    bairro = models.CharField(max_length=150)
    descricao = models.TextField()
    data_registro = models.DateTimeField()
    status = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'ocorrencia'


class Rota(models.Model):
    id_rota = models.AutoField(primary_key=True)
    bairro = models.CharField(max_length=150)
    distancia_km = models.DecimalField(max_digits=8, decimal_places=2)
    horario_previsto_inicio = models.TimeField()
    horario_previsto_fim = models.TimeField()
    ativo = models.BooleanField()
    criado_em = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'rota'


class Usuario(models.Model):
    id_usuario = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=150)
    email = models.CharField(unique=True, max_length=150)
    senha_hash = models.CharField(max_length=255)
    perfil = models.CharField(max_length=20)
    ativo = models.BooleanField()
    criado_em = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'usuario'


class Veiculo(models.Model):
    id_veiculo = models.AutoField(primary_key=True)
    placa = models.CharField(unique=True, max_length=10)
    modelo = models.CharField(max_length=100)
    capacidade_kg = models.DecimalField(max_digits=10, decimal_places=2)
    id_empresa = models.ForeignKey(Empresa, models.DO_NOTHING, db_column='id_empresa')
    ativo = models.BooleanField()
    criado_em = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'veiculo'
