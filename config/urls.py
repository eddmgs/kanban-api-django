
from django.contrib import admin
from django.urls import include, path

from tarefas.views import notificacoes, pagina_kanban, resumo_tarefas


urlpatterns = [
    path("", pagina_kanban, name="kanban"),
    path("admin/", admin.site.urls),

    path(
        "api/tarefas/resumo/",
        resumo_tarefas,
        name="resumo-tarefas",
    ),

    path("api/notificacoes/", notificacoes, name="notificacoes"),

    path("api/", include("tarefas.urls")),
]
