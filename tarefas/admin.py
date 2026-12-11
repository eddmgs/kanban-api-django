from django.contrib import admin

from .models import Comentario, ItemChecklist, Notificacao, Quadro, Tarefa, Usuario


@admin.register(Quadro)
class QuadroAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "arquivado", "criado_em")
    list_filter = ("arquivado", "criado_em")
    search_fields = ("nome", "descricao")


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "email", "cargo", "ativo")
    list_filter = ("ativo", "cargo")
    search_fields = ("nome", "email", "cargo")


@admin.register(Tarefa)
class TarefaAdmin(admin.ModelAdmin):
    list_display = (
        "id", "titulo", "quadro", "responsavel", "prioridade", "status",
        "prazo", "ordem",
    )
    list_filter = ("status", "prioridade", "quadro", "prazo")
    search_fields = (
        "titulo", "descricao", "quadro__nome", "responsavel__nome",
    )
    ordering = ("ordem", "prazo")


@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    list_display = ("id", "tarefa", "autor", "criado_em", "editado")
    list_filter = ("editado", "criado_em")
    search_fields = ("texto", "tarefa__titulo", "autor__nome")


@admin.register(ItemChecklist)
class ItemChecklistAdmin(admin.ModelAdmin):
    list_display = ("id", "tarefa", "texto", "concluido", "ordem")
    list_filter = ("concluido",)
    search_fields = ("texto", "tarefa__titulo")


@admin.register(Notificacao)
class NotificacaoAdmin(admin.ModelAdmin):
    list_display = ("id", "tarefa", "mensagem", "lida", "criado_em")
    list_filter = ("lida", "criado_em")
    search_fields = ("mensagem", "tarefa__titulo")
