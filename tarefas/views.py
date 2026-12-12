from django.db.models import ProtectedError
from django.shortcuts import render
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter
from rest_framework.response import Response

from .models import Comentario, ItemChecklist, Notificacao, Quadro, Tarefa, Usuario
from .serializers import (
    ComentarioCompletoSerializer,
    ComentarioSerializer,
    ItemChecklistSerializer,
    NotificacaoSerializer,
    QuadroSerializer,
    TarefaSerializer,
    UsuarioSerializer,
)


def parametro_inteiro(request, nome):
    """Lê um query param que deve ser um ID. Retorna None se não foi enviado."""
    valor = request.query_params.get(nome)
    if valor is None or valor.strip() == "":
        return None
    try:
        return int(valor)
    except ValueError:
        raise ValidationError({nome: "Informe um ID numérico."})


def parametro_booleano(request, nome, padrao):
    """Lê true/false/todos. 'todos' significa sem filtro (None)."""
    valor = request.query_params.get(nome)
    if valor is None or valor.strip() == "":
        return padrao
    valor = valor.strip().lower()
    if valor in ("true", "1", "sim"):
        return True
    if valor in ("false", "0", "nao", "não"):
        return False
    if valor == "todos":
        return None
    raise ValidationError({nome: "Use true, false ou todos."})


class ExclusaoProtegidaMixin:
    """Converte ProtectedError (on_delete=PROTECT) em HTTP 409 Conflict.

    Sem isso, excluir um registro ainda referenciado (quadro com tarefas,
    usuário autor de comentários) estoura como erro 500.
    """

    mensagem_protegido = "Não é possível excluir: existem registros vinculados."

    def destroy(self, request, *args, **kwargs):
        instancia = self.get_object()
        try:
            self.perform_destroy(instancia)
        except ProtectedError as erro:
            return Response(
                {
                    "detail": self.mensagem_protegido,
                    "registros_vinculados": len(erro.protected_objects),
                },
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class TarefaViewSet(ExclusaoProtegidaMixin, viewsets.ModelViewSet):
    queryset = Tarefa.objects.select_related("quadro", "responsavel").all()
    serializer_class = TarefaSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ["prazo", "prioridade", "status", "id"]
    ordering = ["prazo"]

    def get_queryset(self):
        queryset = super().get_queryset()
        status_filtro = self.request.query_params.get("status")
        prioridade = self.request.query_params.get("prioridade")
        responsavel = self.request.query_params.get("responsavel")
        quadro = self.request.query_params.get("quadro")

        if status_filtro:
            queryset = queryset.filter(status=status_filtro)
        if prioridade:
            queryset = queryset.filter(prioridade=prioridade)
        if responsavel:
            queryset = queryset.filter(responsavel__nome__icontains=responsavel)
        if quadro:
            queryset = queryset.filter(quadro_id=quadro)
        return queryset

    def criar_notificacao(self, tarefa, mensagem):
        Notificacao.objects.create(tarefa=tarefa, mensagem=mensagem)

    def perform_create(self, serializer):
        tarefa = serializer.save()
        self.criar_notificacao(tarefa, f'Tarefa "{tarefa.titulo}" criada.')

    def perform_update(self, serializer):
        status_anterior = serializer.instance.status
        tarefa = serializer.save()
        if tarefa.status != status_anterior:
            self.criar_notificacao(
                tarefa,
                f'Tarefa movida para "{tarefa.get_status_display()}".',
            )
        else:
            self.criar_notificacao(tarefa, f'Tarefa "{tarefa.titulo}" atualizada.')

    @action(detail=True, methods=["post"], url_path="duplicar")
    def duplicar(self, request, pk=None):
        original = self.get_object()
        copia = Tarefa.objects.create(
            titulo=f"{original.titulo[:143]} (cópia)",
            descricao=original.descricao,
            quadro=original.quadro,
            responsavel=original.responsavel,
            prioridade=original.prioridade,
            status=Tarefa.Status.A_FAZER,
            prazo=original.prazo,
            ordem=original.ordem,
        )
        for item in original.itens_checklist.all():
            ItemChecklist.objects.create(
                tarefa=copia, texto=item.texto, ordem=item.ordem
            )
        self.criar_notificacao(copia, f'Tarefa "{original.titulo}" duplicada.')
        return Response(
            self.get_serializer(copia).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["get", "post"], url_path="checklist")
    def checklist(self, request, pk=None):
        tarefa = self.get_object()
        if request.method == "GET":
            itens = tarefa.itens_checklist.all()
            return Response(ItemChecklistSerializer(itens, many=True).data)

        serializer = ItemChecklistSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = serializer.save(tarefa=tarefa)
        self.criar_notificacao(tarefa, "Item adicionado ao checklist.")
        return Response(
            ItemChecklistSerializer(item).data,
            status=status.HTTP_201_CREATED,
        )

    @action(
        detail=True,
        methods=["patch", "delete"],
        url_path=r"checklist/(?P<item_id>[^/.]+)",
    )
    def item_checklist(self, request, pk=None, item_id=None):
        tarefa = self.get_object()
        try:
            item = tarefa.itens_checklist.get(pk=item_id)
        except ItemChecklist.DoesNotExist:
            return Response(
                {"detail": "Item não encontrado."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if request.method == "DELETE":
            self.criar_notificacao(tarefa, "Item removido do checklist.")
            item.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)

        serializer = ItemChecklistSerializer(
            item, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        item = serializer.save()
        self.criar_notificacao(tarefa, "Item do checklist atualizado.")
        return Response(ItemChecklistSerializer(item).data)

    @action(detail=True, methods=["get", "post"], url_path="comentarios")
    def comentarios(self, request, pk=None):
        tarefa = self.get_object()
        if request.method == "GET":
            comentarios = tarefa.comentarios.select_related("autor").all()
            return Response(ComentarioSerializer(comentarios, many=True).data)

        serializer = ComentarioSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comentario = serializer.save(tarefa=tarefa)
        self.criar_notificacao(tarefa, "Comentário adicionado.")
        return Response(
            ComentarioSerializer(comentario).data,
            status=status.HTTP_201_CREATED,
        )

    @action(
        detail=True,
        methods=["patch"],
        url_path=r"comentarios/(?P<comentario_id>[^/.]+)",
    )
    def editar_comentario(self, request, pk=None, comentario_id=None):
        tarefa = self.get_object()
        try:
            comentario = tarefa.comentarios.get(pk=comentario_id)
        except Comentario.DoesNotExist:
            return Response(
                {"detail": "Comentário não encontrado."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = ComentarioSerializer(
            comentario, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        comentario = serializer.save()
        self.criar_notificacao(tarefa, "Comentário editado.")
        return Response(ComentarioSerializer(comentario).data)

    @action(detail=True, methods=["post"], url_path="mover")
    def mover(self, request, pk=None):
        tarefa = self.get_object()
        fluxo = {
            Tarefa.Status.A_FAZER: Tarefa.Status.FAZENDO,
            Tarefa.Status.FAZENDO: Tarefa.Status.FEITO,
        }

        if tarefa.status == Tarefa.Status.FEITO:
            return Response(
                {"detail": "A tarefa já está na última coluna (feito) e não pode avançar."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        tarefa.status = fluxo[tarefa.status]
        tarefa.save(update_fields=["status"])
        self.criar_notificacao(
            tarefa, f'Tarefa movida para "{tarefa.get_status_display()}".'
        )
        return Response(self.get_serializer(tarefa).data, status=status.HTTP_200_OK)


@api_view(["GET"])
def resumo_tarefas(request):
    """Retorna a quantidade de tarefas em cada coluna do quadro."""
    contagens = {
        Tarefa.Status.A_FAZER: Tarefa.objects.filter(status=Tarefa.Status.A_FAZER).count(),
        Tarefa.Status.FAZENDO: Tarefa.objects.filter(status=Tarefa.Status.FAZENDO).count(),
        Tarefa.Status.FEITO: Tarefa.objects.filter(status=Tarefa.Status.FEITO).count(),
    }
    return Response({"total": sum(contagens.values()), "por_status": contagens})


def pagina_kanban(request):
    return render(request, "tarefas/kanban.html")


@api_view(["GET", "PATCH"])
def notificacoes(request):
    if request.method == "GET":
        notificacoes_pendentes = Notificacao.objects.select_related("tarefa")[:50]
        return Response(
            NotificacaoSerializer(notificacoes_pendentes, many=True).data
        )

    ids = request.data.get("ids", [])
    atualizadas = Notificacao.objects.filter(id__in=ids).update(lida=True)
    return Response({"atualizadas": atualizadas})


class QuadroViewSet(ExclusaoProtegidaMixin, viewsets.ModelViewSet):
    """CRUD de quadros.

    A listagem esconde quadros arquivados por padrão (o front usa isso nos
    selects); use ?arquivado=true|false|todos. As rotas de detalhe enxergam
    todos, para ser possível desarquivar.
    """

    queryset = Quadro.objects.all()
    serializer_class = QuadroSerializer
    mensagem_protegido = (
        "Não é possível excluir o quadro: existem tarefas vinculadas a ele. "
        "Mova ou exclua as tarefas antes, ou arquive o quadro."
    )

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "list":
            arquivado = parametro_booleano(self.request, "arquivado", padrao=False)
            if arquivado is not None:
                queryset = queryset.filter(arquivado=arquivado)
        return queryset


class UsuarioViewSet(ExclusaoProtegidaMixin, viewsets.ModelViewSet):
    """CRUD de usuários. A listagem traz só ativos; use ?ativo=true|false|todos."""

    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    mensagem_protegido = (
        "Não é possível excluir o usuário: ele é autor de comentários. "
        "Desative o usuário em vez de excluí-lo."
    )

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "list":
            ativo = parametro_booleano(self.request, "ativo", padrao=True)
            if ativo is not None:
                queryset = queryset.filter(ativo=ativo)
        return queryset


class ComentarioViewSet(ExclusaoProtegidaMixin, viewsets.ModelViewSet):
    """CRUD de comentários, com filtros ?tarefa=<id> e ?autor=<id>."""

    queryset = Comentario.objects.select_related("autor", "tarefa")
    serializer_class = ComentarioCompletoSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "list":
            tarefa_id = parametro_inteiro(self.request, "tarefa")
            autor_id = parametro_inteiro(self.request, "autor")
            if tarefa_id is not None:
                queryset = queryset.filter(tarefa_id=tarefa_id)
            if autor_id is not None:
                queryset = queryset.filter(autor_id=autor_id)
        return queryset

    def perform_create(self, serializer):
        comentario = serializer.save()
        Notificacao.objects.create(
            tarefa=comentario.tarefa, mensagem="Comentário adicionado."
        )

    def perform_update(self, serializer):
        comentario = serializer.save()
        if comentario.editado:
            Notificacao.objects.create(
                tarefa=comentario.tarefa, mensagem="Comentário editado."
            )
