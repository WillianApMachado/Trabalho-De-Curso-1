from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # ── Páginas ──────────────────────────────
    path('', views.home_view, name='home'),
    path('mapa/', views.mapa_view, name='mapa'),
    path('status/', views.status_view, name='status'),
    path('ocorrencias/', views.ocorrencias_view, name='ocorrencias'),
    path('login/', views.login_view, name='login'),
    path('cadastro/', views.cadastro_view, name='cadastro'),

    # ── APIs ─────────────────────────────────
    path('api/telemetria/<str:veiculo_id>/', views.api_telemetria_live, name='api_telemetria_live'),
    path('api/status/<str:bairro>/', views.api_status_bairro, name='api_status_bairro'),
    path('api/ocorrencias/', views.api_listar_ocorrencias, name='api_listar_ocorrencias'),
    path('api/ocorrencias/criar/', views.api_criar_ocorrencia, name='api_criar_ocorrencia'),
]