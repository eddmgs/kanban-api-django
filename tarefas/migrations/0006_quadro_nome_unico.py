from django.db import migrations, models


def renomear_duplicados(apps, schema_editor):

    Quadro = apps.get_model("tarefas", "Quadro")
    usados = set()
    for quadro in Quadro.objects.order_by("id"):
        nome = quadro.nome
        numero = 2
        while nome.lower() in usados:
            sufixo = f" ({numero})"
            nome = quadro.nome[: 100 - len(sufixo)] + sufixo
            numero += 1
        usados.add(nome.lower())
        if nome != quadro.nome:
            quadro.nome = nome
            quadro.save(update_fields=["nome"])


class Migration(migrations.Migration):
    dependencies = [("tarefas", "0005_notificacao")]

    operations = [
        migrations.RunPython(renomear_duplicados, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="quadro",
            name="nome",
            field=models.CharField(
                error_messages={"unique": "Já existe um quadro com este nome."},
                max_length=100,
                unique=True,
                verbose_name="Nome",
            ),
        ),
    ]
