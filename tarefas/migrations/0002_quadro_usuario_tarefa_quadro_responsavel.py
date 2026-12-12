import hashlib

import django.db.models.deletion
from django.db import migrations, models


def migrar_tarefas_existentes(apps, schema_editor):
    """Tarefas que já existiam precisam de um quadro (campo obrigatório)."""
    Tarefa = apps.get_model("tarefas", "Tarefa")
    Quadro = apps.get_model("tarefas", "Quadro")
    Usuario = apps.get_model("tarefas", "Usuario")
    banco = schema_editor.connection.alias

    if Tarefa.objects.using(banco).exists():
        quadro = Quadro.objects.using(banco).create(
            nome="Quadro Geral",
            descricao="Criado na migração para as tarefas que já existiam.",
        )
        Tarefa.objects.using(banco).update(quadro=quadro)

    usuarios_por_nome = {}
    tarefas = Tarefa.objects.using(banco).only(
        "id", "responsavel", "responsavel_usuario"
    )
    for tarefa in tarefas.iterator():
        nome = (tarefa.responsavel or "").strip()
        if not nome:
            continue

        chave = nome.casefold()
        usuario = usuarios_por_nome.get(chave)
        if usuario is None:
            identificador = hashlib.sha256(chave.encode("utf-8")).hexdigest()[:16]
            email = f"responsavel-{identificador}@migration.invalid"
            sufixo = 1
            while Usuario.objects.using(banco).filter(email=email).exists():
                email = f"responsavel-{identificador}-{sufixo}@migration.invalid"
                sufixo += 1
            usuario = Usuario.objects.using(banco).create(
                nome=nome[:120],
                email=email,
                cargo="Importado na migração",
                ativo=True,
            )
            usuarios_por_nome[chave] = usuario

        tarefa.responsavel_usuario = usuario
        tarefa.save(using=banco, update_fields=["responsavel_usuario"])


def restaurar_responsaveis_como_texto(apps, schema_editor):
    """Restaura o texto antigo ao reverter a migração."""
    Tarefa = apps.get_model("tarefas", "Tarefa")
    banco = schema_editor.connection.alias
    tarefas = Tarefa.objects.using(banco).select_related("responsavel_usuario")
    for tarefa in tarefas.iterator():
        usuario = tarefa.responsavel_usuario
        tarefa.responsavel = usuario.nome if usuario else ""
        tarefa.save(using=banco, update_fields=["responsavel"])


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
        migrations.AddField(
            model_name="tarefa",
            name="responsavel_usuario",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="tarefas", to="tarefas.usuario", verbose_name="Responsável"),
        ),
        # quadro entra como opcional, recebe o quadro padrão e só depois vira obrigatório.
        migrations.AddField(
            model_name="tarefa",
            name="quadro",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name="tarefas", to="tarefas.quadro", verbose_name="Quadro"),
        ),
        migrations.RunPython(
            migrar_tarefas_existentes,
            restaurar_responsaveis_como_texto,
        ),
        # O texto antigo só é removido depois de copiar os nomes para Usuario.
        migrations.RemoveField(
            model_name="tarefa",
            name="responsavel",
        ),
        migrations.RenameField(
            model_name="tarefa",
            old_name="responsavel_usuario",
            new_name="responsavel",
        ),
        migrations.AlterField(
            model_name="tarefa",
            name="quadro",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="tarefas", to="tarefas.quadro", verbose_name="Quadro"),
        ),
    ]
