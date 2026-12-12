from django.utils import timezone
from rest_framework import serializers

from .models import Comentario, ItemChecklist, Notificacao, Quadro, Tarefa, Usuario


class QuadroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Quadro
        fields = ["id", "nome", "descricao", "arquivado", "criado_em"]
        read_only_fields = ["id", "criado_em"]


class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ["id", "nome", "email", "cargo", "ativo"]
        read_only_fields = ["id"]


class ItemChecklistSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemChecklist
        fields = ["id", "texto", "concluido", "ordem", "criado_em"]
        read_only_fields = ["id", "criado_em"]


class ComentarioSerializer(serializers.ModelSerializer):
    autor_nome = serializers.CharField(source="autor.nome", read_only=True)

    class Meta:
        model = Comentario
        fields = ["id", "autor", "autor_nome", "texto", "criado_em", "editado", "editado_em"]
        read_only_fields = ["id", "criado_em", "editado", "editado_em"]

    def validate_texto(self, value):
        if not value.strip():
            raise serializers.ValidationError("O comentário não pode ficar vazio.")
        return value.strip()


class NotificacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notificacao
        fields = ["id", "tarefa", "mensagem", "lida", "criado_em"]
        read_only_fields = ["id", "tarefa", "mensagem", "criado_em"]

# Cria automaticamente a conversão com base na tabela "Tarefa"
class TarefaSerializer(serializers.ModelSerializer):
    # Campos só de leitura: mostram o nome em vez de apenas o id da relação.
    quadro_nome = serializers.CharField(source="quadro.nome", read_only=True)
    quadro_arquivado = serializers.BooleanField(
        source="quadro.arquivado", read_only=True
    )
    responsavel_nome = serializers.CharField(
        source="responsavel.nome", read_only=True, default=None
    )

    class Meta:
        model = Tarefa
        fields = [
            "id",
            "titulo",
            "descricao",
            "quadro",
            "quadro_nome",
            "quadro_arquivado",
            "responsavel",
            "responsavel_nome",
            "prioridade",
            "status",
            "prazo",
            "ordem",
            "criado_em",
        ]
        read_only_fields = ["id", "criado_em"]

    # Validação do titulo, pois tem que ter no minimo 3 caracteres
    def validate_titulo(self, value):
        titulo = value.strip()
        if len(titulo) < 3:
            raise serializers.ValidationError(
                "O título deve ter no mínimo 3 caracteres."
            )
        return titulo

    def validate_prazo(self, value):
        # A regra é aplicada na criação; tarefas existentes podem ser editadas
        # sem bloquear atualizações por causa de um prazo que ficou no passado.
        if self.instance is None and value < timezone.localdate():
            raise serializers.ValidationError(
                "O prazo não pode ser anterior à data de hoje."
            )
        return value

    def validate_status(self, value):
        # Tarefa concluída é a última coluna: não pode voltar para outra.
        # Vale para PUT, PATCH e arrastar-e-soltar, pois todos passam por aqui.
        # Reenviar "feito" não é mudança, então editar outros campos continua ok.
        if (
            self.instance is not None
            and self.instance.status == Tarefa.Status.FEITO
            and value != self.instance.status
        ):
            raise serializers.ValidationError(
                "Tarefa concluída (feito) não pode mudar de status."
            )
        return value
