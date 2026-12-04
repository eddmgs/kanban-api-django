from django.shortcuts import render
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.filters import OrderingFilter
from rest_framework.response import Response


from .models import Tarefa
from .serializers import TarefaSerializer


class TarefaViewSet(viewsets.ModelViewSet):
    queryset = Tarefa.objects.all()
    serializer_class = TarefaSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ["prazo", "prioridade", "status", "id"]
    ordering = ["prazo"]

    def get_queryset(self):
        queryset = super().get_queryset()
        status_filtro = self.request.query_params.get("status")
        prioridade = self.request.query_params.get("prioridade")
        responsavel = self.request.query_params.get("responsavel")

        if status_filtro:
            queryset = queryset.filter(status=status_filtro)
        if prioridade:
            queryset = queryset.filter(prioridade=prioridade)
        if responsavel:
            queryset = queryset.filter(responsavel__icontains=responsavel)
        return queryset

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


from django.shortcuts import render

def pagina_kanban(request):
    return render(request, "tarefas/kanban.html")
