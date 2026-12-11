import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("tarefas", "0003_comentario")]

    operations = [
        migrations.CreateModel(
            name="ItemChecklist",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("texto", models.CharField(max_length=200, verbose_name="Item")),
                ("concluido", models.BooleanField(default=False, verbose_name="Concluído")),
                ("ordem", models.PositiveIntegerField(default=0, verbose_name="Ordem")),
                ("criado_em", models.DateTimeField(auto_now_add=True, verbose_name="Criado em")),
                ("tarefa", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="itens_checklist", to="tarefas.tarefa", verbose_name="Tarefa")),
            ],
            options={
                "verbose_name": "Item do checklist",
                "verbose_name_plural": "Itens do checklist",
                "ordering": ["ordem", "id"],
            },
        ),
    ]
