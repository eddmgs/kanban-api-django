import django.db.models.deletion
from django.db import migrations, models


def criar_quadro_padrao(apps, schema_editor):
    """Tarefas que já existiam precisam de um quadro (campo obrigatório)."""
    Tarefa = apps.get_model("tarefas", "Tarefa")
    Quadro = apps.get_model("tarefas", "Quadro")
    if Tarefa.objects.exists():
        quadro = Quadro.objects.create(
            nome="Quadro Geral",
            descricao="Criado na migração para as tarefas que já existiam.",
        )
        Tarefa.objects.update(quadro=quadro)


class Migration(migrations.Migration):

    dependencies = [
        ("tarefas", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Quadro",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(max_length=100, verbose_name="Nome")),
                ("descricao", models.TextField(blank=True, verbose_name="Descrição")),
                ("arquivado", models.BooleanField(default=False, verbose_name="Arquivado")),
                ("criado_em", models.DateTimeField(auto_now_add=True, verbose_name="Criado em")),
            ],
            options={
                "verbose_name": "Quadro",
                "verbose_name_plural": "Quadros",
                "ordering": ["nome", "id"],
            },
        ),
        migrations.CreateModel(
            name="Usuario",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(max_length=120, verbose_name="Nome")),
                ("email", models.EmailField(max_length=254, unique=True, verbose_name="E-mail")),
                ("cargo", models.CharField(max_length=60, verbose_name="Cargo")),
                ("ativo", models.BooleanField(default=True, verbose_name="Ativo")),
            ],
            options={
                "verbose_name": "Usuário",
                "verbose_name_plural": "Usuários",
                "ordering": ["nome", "id"],
            },
        ),
        # O antigo responsavel (texto) é removido; o novo é uma FK opcional.
        migrations.RemoveField(
            model_name="tarefa",
            name="responsavel",
        ),
        migrations.AddField(
            model_name="tarefa",
            name="responsavel",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="tarefas", to="tarefas.usuario", verbose_name="Responsável"),
        ),
        # quadro entra como opcional, recebe o quadro padrão e só depois vira obrigatório.
        migrations.AddField(
            model_name="tarefa",
            name="quadro",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name="tarefas", to="tarefas.quadro", verbose_name="Quadro"),
        ),
        migrations.RunPython(criar_quadro_padrao, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="tarefa",
            name="quadro",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="tarefas", to="tarefas.quadro", verbose_name="Quadro"),
        ),
    ]
