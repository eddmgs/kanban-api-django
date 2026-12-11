import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("tarefas", "0004_checklist")]

    operations = [
        migrations.CreateModel(
            name="Notificacao",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("mensagem", models.CharField(max_length=255, verbose_name="Mensagem")),
                ("lida", models.BooleanField(default=False, verbose_name="Lida")),
                ("criado_em", models.DateTimeField(auto_now_add=True, verbose_name="Criada em")),
                ("tarefa", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="notificacoes", to="tarefas.tarefa", verbose_name="Tarefa")),
            ],
            options={
                "verbose_name": "Notificação",
                "verbose_name_plural": "Notificações",
                "ordering": ["-criado_em", "-id"],
            },
        ),
    ]
