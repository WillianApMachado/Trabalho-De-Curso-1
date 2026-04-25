from django.contrib import admin
from .models import (
    Anomalia, Coleta, Empresa, Ico, Ocorrencia, Rota, Usuario, Veiculo
)


@admin.register(Anomalia)
class AnomaliaAdmin(admin.ModelAdmin):
    list_display = ('id_anomalia', 'tipo', 'score_anomalia', 'detectado_em')
    list_filter = ('tipo', 'detectado_em')
    search_fields = ('tipo',)
    readonly_fields = ('detectado_em',)


@admin.register(Coleta)
class ColetaAdmin(admin.ModelAdmin):
    list_display = ('id_coleta', 'id_veiculo', 'id_rota', 'status', 'data_inicio')
    list_filter = ('status', 'data_inicio')
    search_fields = ('id_veiculo__placa',)


@admin.register(Empresa)
class EmpresaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'cnpj', 'email', 'ativo')
    list_filter = ('ativo',)
    search_fields = ('nome', 'cnpj', 'email')


@admin.register(Ico)
class IcoAdmin(admin.ModelAdmin):
    list_display = ('bairro', 'periodo_referencia', 'valor_ico', 'total_coletas')
    list_filter = ('bairro', 'periodo_referencia')
    search_fields = ('bairro',)


@admin.register(Ocorrencia)
class OcorrenciaAdmin(admin.ModelAdmin):
    list_display = ('id_ocorrencia', 'bairro', 'status', 'data_registro')
    list_filter = ('status', 'data_registro')
    search_fields = ('bairro', 'descricao')


@admin.register(Rota)
class RotaAdmin(admin.ModelAdmin):
    list_display = ('id_rota', 'bairro', 'distancia_km', 'ativo')
    list_filter = ('ativo', 'bairro')
    search_fields = ('bairro',)


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('nome', 'email', 'perfil', 'ativo')
    list_filter = ('perfil', 'ativo')
    search_fields = ('nome', 'email')


@admin.register(Veiculo)
class VeiculoAdmin(admin.ModelAdmin):
    list_display = ('placa', 'modelo', 'capacidade_kg', 'ativo')
    list_filter = ('ativo', 'id_empresa')
    search_fields = ('placa', 'modelo')
