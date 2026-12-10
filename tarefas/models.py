from django.db import models


class Quadro(models.Model):
    nome = models.CharField("Nome", max_length=100)
    descricao = models.TextField("Descrição", blank=True)
    arquivado = models.BooleanField("Arquivado", default=False)
    criado_em = models.DateTimeField("Criado em", auto_now_add=True)

    class Meta:
        ordering = ["nome", "id"]
        verbose_name = "Quadro"
        verbose_name_plural = "Quadros"

    def __str__(self):
        return self.nome


class Usuario(models.Model):
    # Modelo próprio do app (pessoa da equipe); não é o User do Django.
    nome = models.CharField("Nome", max_length=120)
    email = models.EmailField("E-mail", unique=True)
    cargo = models.CharField("Cargo", max_length=60)
    ativo = models.BooleanField("Ativo", default=True)

    class Meta:
        ordering = ["nome", "id"]
        verbose_name = "Usuário"
        verbose_name_plural = "Usuários"

    def __str__(self):
        return self.nome


class Tarefa(models.Model):
    class Prioridade(models.TextChoices):
        BAIXA = "baixa", "Baixa"
        MEDIA = "media", "Média"
        ALTA = "alta", "Alta"

    class Status(models.TextChoices):
        A_FAZER = "a_fazer", "A fazer"
        FAZENDO = "fazendo", "Fazendo"
        FEITO = "feito", "Feito"

    titulo = models.CharField("Título", max_length=150)
    descricao = models.TextField("Descrição", blank=True)
    quadro = models.ForeignKey(
        Quadro, on_delete=models.PROTECT, related_name="tarefas",
        verbose_name="Quadro",
    )
    responsavel = models.ForeignKey(
        Usuario, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="tarefas", verbose_name="Responsável",
    )
    prioridade = models.CharField(
        "Prioridade", max_length=10, choices=Prioridade.choices,
        default=Prioridade.MEDIA,
    )
    status = models.CharField(
        "Status", max_length=10, choices=Status.choices,
        default=Status.A_FAZER,
    )
    prazo = models.DateField("Prazo")
    ordem = models.IntegerField("Ordem", default=0)
    criado_em = models.DateTimeField("Criado em", auto_now_add=True)

    class Meta:
        ordering = ["ordem", "prazo", "id"]
        verbose_name = "Tarefa"
        verbose_name_plural = "Tarefas"

    def __str__(self):
        return self.titulo


class Comentario(models.Model):
    tarefa = models.ForeignKey(
        Tarefa, on_delete=models.CASCADE, related_name="comentarios",
        verbose_name="Tarefa",
    )
    autor = models.ForeignKey(
        Usuario, on_delete=models.PROTECT, related_name="comentarios",
        verbose_name="Autor",
    )
    texto = models.TextField("Texto")
    criado_em = models.DateTimeField("Criado em", auto_now_add=True)
    editado = models.BooleanField("Editado", default=False)
    editado_em = models.DateTimeField("Editado em", null=True, blank=True)

    class Meta:
        ordering = ["criado_em", "id"]
        verbose_name = "Comentário"
        verbose_name_plural = "Comentários"

    def __str__(self):
        return f"Comentário de {self.autor} em {self.tarefa}"
