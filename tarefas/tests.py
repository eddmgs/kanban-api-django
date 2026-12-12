from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Comentario, ItemChecklist, Notificacao, Quadro, Tarefa, Usuario


class TarefaAPITests(APITestCase):
    def setUp(self):
        self.quadro = Quadro.objects.create(nome="Projeto")
        self.usuario = Usuario.objects.create(
            nome="Ana", email="ana@example.com", cargo="Desenvolvedora"
        )
        self.payload = {
            "titulo": "Preparar apresentação",
            "descricao": "Revisar a API do quadro.",
            "quadro": self.quadro.pk,
            "responsavel": self.usuario.pk,
            "prioridade": "alta",
            "status": "a_fazer",
            "prazo": (timezone.localdate() + timedelta(days=7)).isoformat(),
            "ordem": 1,
        }

    def criar_tarefa(self, **sobrescritos):
        dados = {**self.payload, **sobrescritos}
        dados.pop("quadro")
        responsavel_id = dados.pop("responsavel")
        return Tarefa.objects.create(
            **dados,
            quadro=self.quadro,
            responsavel=self.usuario if responsavel_id else None,
        )

    def test_criar_e_listar_tarefa(self):
        response = self.client.post("/api/tarefas/", self.payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["titulo"], self.payload["titulo"])
        lista = self.client.get("/api/tarefas/")
        self.assertEqual(lista.status_code, status.HTTP_200_OK)
        self.assertEqual(len(lista.data), 1)

    def test_titulo_curto_retorna_400(self):
        payload = {**self.payload, "titulo": "Oi"}
        response = self.client.post("/api/tarefas/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("mínimo 3 caracteres", str(response.data["titulo"]))

    def test_prazo_passado_na_criacao_retorna_400(self):
        payload = {**self.payload, "prazo": (timezone.localdate() - timedelta(days=1)).isoformat()}
        response = self.client.post("/api/tarefas/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filtros(self):
        self.criar_tarefa(prazo=timezone.localdate() + timedelta(days=7))
        response = self.client.get("/api/tarefas/?status=a_fazer&prioridade=alta&responsavel=an")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_mover_ate_feito_e_bloquear_avanco(self):
        tarefa = self.criar_tarefa(prazo=timezone.localdate() + timedelta(days=7))
        url = f"/api/tarefas/{tarefa.pk}/mover/"
        primeira = self.client.post(url)
        self.assertEqual(primeira.status_code, status.HTTP_200_OK)
        self.assertEqual(primeira.data["status"], "fazendo")
        segunda = self.client.post(url)
        self.assertEqual(segunda.data["status"], "feito")
        terceira = self.client.post(url)
        self.assertEqual(terceira.status_code, status.HTTP_400_BAD_REQUEST)

    def test_resumo(self):
        response = self.client.get("/api/tarefas/resumo/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total"], 0)

    def test_id_inexistente(self):
        response = self.client.get("/api/tarefas/999999/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_put_substitui_tarefa(self):
        tarefa = self.criar_tarefa(prazo=timezone.localdate() + timedelta(days=7))
        bruno = Usuario.objects.create(
            nome="Bruno", email="bruno@example.com", cargo="Desenvolvedor"
        )
        novo = {
            **self.payload,
            "titulo": "Apresentação revisada",
            "responsavel": bruno.pk,
            "prioridade": "baixa",
            "status": "fazendo",
        }
        response = self.client.put(f"/api/tarefas/{tarefa.pk}/", novo, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        tarefa.refresh_from_db()
        self.assertEqual(tarefa.titulo, "Apresentação revisada")
        self.assertEqual(tarefa.responsavel, bruno)
        self.assertEqual(tarefa.prioridade, "baixa")
        self.assertEqual(tarefa.status, "fazendo")

    def test_put_incompleto_retorna_400(self):
        tarefa = self.criar_tarefa(prazo=timezone.localdate() + timedelta(days=7))
        response = self.client.put(
            f"/api/tarefas/{tarefa.pk}/", {"titulo": "Só o título"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("quadro", response.data)
        self.assertIn("prazo", response.data)

    def test_put_permite_prazo_passado_na_edicao(self):
        tarefa = self.criar_tarefa(prazo=timezone.localdate() - timedelta(days=3))
        novo = {**self.payload, "titulo": "Tarefa atrasada", "prazo": tarefa.prazo.isoformat()}
        response = self.client.put(f"/api/tarefas/{tarefa.pk}/", novo, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_patch_altera_apenas_campo_enviado(self):
        tarefa = self.criar_tarefa(prazo=timezone.localdate() + timedelta(days=7))
        response = self.client.patch(
            f"/api/tarefas/{tarefa.pk}/", {"prioridade": "baixa"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["prioridade"], "baixa")
        tarefa.refresh_from_db()
        self.assertEqual(tarefa.prioridade, "baixa")
        self.assertEqual(tarefa.titulo, self.payload["titulo"])
        self.assertEqual(tarefa.responsavel, self.usuario)

    def test_patch_titulo_curto_retorna_400(self):
        tarefa = self.criar_tarefa(prazo=timezone.localdate() + timedelta(days=7))
        response = self.client.patch(
            f"/api/tarefas/{tarefa.pk}/", {"titulo": "Oi"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        tarefa.refresh_from_db()
        self.assertEqual(tarefa.titulo, self.payload["titulo"])

    def test_delete_remove_tarefa(self):
        tarefa = self.criar_tarefa(prazo=timezone.localdate() + timedelta(days=7))
        response = self.client.delete(f"/api/tarefas/{tarefa.pk}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Tarefa.objects.filter(pk=tarefa.pk).exists())
        depois = self.client.get(f"/api/tarefas/{tarefa.pk}/")
        self.assertEqual(depois.status_code, status.HTTP_404_NOT_FOUND)

    def test_metodo_nao_permitido_na_rota_base(self):
        put = self.client.put("/api/tarefas/", self.payload, format="json")
        self.assertEqual(put.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        patch = self.client.patch("/api/tarefas/", self.payload, format="json")
        self.assertEqual(patch.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        delete = self.client.delete("/api/tarefas/")
        self.assertEqual(delete.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_patch_nao_permite_mudar_status_de_tarefa_feita(self):
        tarefa = self.criar_tarefa(status=Tarefa.Status.FEITO)
        response = self.client.patch(
            f"/api/tarefas/{tarefa.pk}/",
            {"status": Tarefa.Status.FAZENDO},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        tarefa.refresh_from_db()
        self.assertEqual(tarefa.status, Tarefa.Status.FEITO)

    def test_checklist_cria_atualiza_e_remove_item(self):
        tarefa = self.criar_tarefa()
        url = f"/api/tarefas/{tarefa.pk}/checklist/"
        criado = self.client.post(url, {"texto": "Revisar tela"}, format="json")
        self.assertEqual(criado.status_code, status.HTTP_201_CREATED)
        item_id = criado.data["id"]

        atualizado = self.client.patch(
            f"{url}{item_id}/", {"concluido": True}, format="json"
        )
        self.assertEqual(atualizado.status_code, status.HTTP_200_OK)
        self.assertTrue(atualizado.data["concluido"])

        removido = self.client.delete(f"{url}{item_id}/")
        self.assertEqual(removido.status_code, status.HTTP_204_NO_CONTENT)

    def test_comentario_pode_ser_criado_e_editado(self):
        tarefa = self.criar_tarefa()
        url = f"/api/tarefas/{tarefa.pk}/comentarios/"
        criado = self.client.post(
            url,
            {"autor": self.usuario.pk, "texto": "Comentário inicial"},
            format="json",
        )
        self.assertEqual(criado.status_code, status.HTTP_201_CREATED)
        comentario_id = criado.data["id"]

        atualizado = self.client.patch(
            f"{url}{comentario_id}/",
            {"texto": "Comentário corrigido"},
            format="json",
        )
        self.assertEqual(atualizado.status_code, status.HTTP_200_OK)
        self.assertTrue(atualizado.data["editado"])
        self.assertIsNotNone(atualizado.data["editado_em"])

    def test_duplicar_copia_tarefa_e_notifica(self):
        tarefa = self.criar_tarefa(status=Tarefa.Status.FAZENDO)
        self.client.post(
            f"/api/tarefas/{tarefa.pk}/checklist/",
            {"texto": "Item copiado"},
            format="json",
        )

        response = self.client.post(f"/api/tarefas/{tarefa.pk}/duplicar/")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], Tarefa.Status.A_FAZER)
        self.assertEqual(response.data["quadro"], self.quadro.pk)
        self.assertEqual(response.data["responsavel"], self.usuario.pk)
        self.assertEqual(
            ItemChecklist.objects.filter(tarefa_id=response.data["id"]).count(),
            1,
        )
        notificacoes = self.client.get("/api/notificacoes/").data
        self.assertTrue(any("duplicada" in item["mensagem"] for item in notificacoes))

    def test_editar_tarefa_cria_notificacao(self):
        tarefa = self.criar_tarefa()
        response = self.client.patch(
            f"/api/tarefas/{tarefa.pk}/", {"titulo": "Título atualizado"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(Notificacao.objects.filter(tarefa=tarefa, mensagem__contains="atualizada").exists())

    def test_rotas_de_quadros_usuarios_e_notificacoes(self):
        tarefa = self.criar_tarefa()
        Notificacao.objects.create(tarefa=tarefa, mensagem="Teste")
        quadros = self.client.get("/api/quadros/")
        usuarios = self.client.get("/api/usuarios/")
        notificacoes = self.client.get("/api/notificacoes/")
        self.assertEqual(quadros.status_code, status.HTTP_200_OK)
        self.assertEqual(usuarios.status_code, status.HTTP_200_OK)
        self.assertEqual(notificacoes.status_code, status.HTTP_200_OK)
        self.assertEqual(quadros.data[0]["id"], self.quadro.pk)
        self.assertEqual(usuarios.data[0]["id"], self.usuario.pk)
        self.assertEqual(notificacoes.data[0]["mensagem"], "Teste")

    def test_lista_comentarios(self):
        tarefa = self.criar_tarefa()
        Comentario.objects.create(tarefa=tarefa, autor=self.usuario, texto="Olá")
        response = self.client.get(f"/api/tarefas/{tarefa.pk}/comentarios/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]["texto"], "Olá")


class QuadroNomeUnicoTests(APITestCase):
    def setUp(self):
        self.quadro = Quadro.objects.create(nome="Projeto")

    def test_nome_repetido_retorna_400(self):
        response = self.client.post("/api/quadros/", {"nome": "Projeto"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("nome", response.data)

    def test_nome_repetido_ignora_maiusculas_e_espacos(self):
        response = self.client.post("/api/quadros/", {"nome": "  PROJETO "}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_banco_recusa_nome_duplicado(self):
        from django.db import IntegrityError, transaction

        with self.assertRaises(IntegrityError), transaction.atomic():
            Quadro.objects.create(nome="Projeto")


class QuadroEUsuarioCRUDTests(APITestCase):
    def test_crud_quadro(self):
        criado = self.client.post("/api/quadros/", {"nome": "Novo"}, format="json")
        self.assertEqual(criado.status_code, status.HTTP_201_CREATED)
        url = f"/api/quadros/{criado.data['id']}/"
        self.assertEqual(
            self.client.put(url, {"nome": "Trocado"}, format="json").status_code,
            status.HTTP_200_OK,
        )
        editado = self.client.patch(url, {"descricao": "d"}, format="json")
        self.assertEqual(editado.data["descricao"], "d")
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)

    def test_listagem_de_quadros_esconde_arquivados_mas_detalhe_enxerga(self):
        ativo = Quadro.objects.create(nome="Ativo")
        arquivado = Quadro.objects.create(nome="Velho", arquivado=True)
        lista = self.client.get("/api/quadros/")
        self.assertEqual([q["id"] for q in lista.data], [ativo.pk])
        self.assertEqual(len(self.client.get("/api/quadros/?arquivado=todos").data), 2)
        self.assertEqual(self.client.get(f"/api/quadros/{arquivado.pk}/").status_code, 200)
        self.assertEqual(
            self.client.get("/api/quadros/?arquivado=talvez").status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_crud_usuario_e_email_unico(self):
        dados = {"nome": "Ana", "email": "ana@x.com", "cargo": "Dev"}
        criado = self.client.post("/api/usuarios/", dados, format="json")
        self.assertEqual(criado.status_code, status.HTTP_201_CREATED)
        repetido = self.client.post("/api/usuarios/", dados, format="json")
        self.assertEqual(repetido.status_code, status.HTTP_400_BAD_REQUEST)
        url = f"/api/usuarios/{criado.data['id']}/"
        self.assertEqual(
            self.client.patch(url, {"cargo": "Líder"}, format="json").data["cargo"], "Líder"
        )
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_204_NO_CONTENT)

    def test_listagem_de_usuarios_so_ativos_por_padrao(self):
        Usuario.objects.create(nome="On", email="on@x.com", cargo="Dev")
        off = Usuario.objects.create(nome="Off", email="off@x.com", cargo="Dev", ativo=False)
        self.assertEqual(len(self.client.get("/api/usuarios/").data), 1)
        self.assertEqual(len(self.client.get("/api/usuarios/?ativo=todos").data), 2)
        self.assertEqual(self.client.get(f"/api/usuarios/{off.pk}/").status_code, 200)


class QuadroNomeUnicoEdicaoTests(APITestCase):
    def setUp(self):
        self.quadro = Quadro.objects.create(nome="Projeto")

    def test_editar_mantendo_o_proprio_nome_e_permitido(self):
        response = self.client.patch(
            f"/api/quadros/{self.quadro.pk}/",
            {"nome": "Projeto", "descricao": "novo"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_renomear_para_nome_de_outro_quadro_retorna_400(self):
        outro = Quadro.objects.create(nome="Outro")
        response = self.client.patch(
            f"/api/quadros/{outro.pk}/", {"nome": "projeto"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ExclusaoProtegidaTests(APITestCase):
    def setUp(self):
        self.quadro = Quadro.objects.create(nome="Com tarefa")
        self.autor = Usuario.objects.create(nome="Autor", email="a@x.com", cargo="Dev")
        self.tarefa = Tarefa.objects.create(
            titulo="Tarefa", quadro=self.quadro, prazo=timezone.localdate()
        )

    def test_excluir_quadro_com_tarefas_retorna_409(self):
        response = self.client.delete(f"/api/quadros/{self.quadro.pk}/")
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(response.data["registros_vinculados"], 1)
        self.assertTrue(Quadro.objects.filter(pk=self.quadro.pk).exists())

    def test_excluir_quadro_vazio_funciona(self):
        vazio = Quadro.objects.create(nome="Vazio")
        response = self.client.delete(f"/api/quadros/{vazio.pk}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_excluir_usuario_autor_de_comentario_retorna_409(self):
        Comentario.objects.create(tarefa=self.tarefa, autor=self.autor, texto="Oi")
        response = self.client.delete(f"/api/usuarios/{self.autor.pk}/")
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertTrue(Usuario.objects.filter(pk=self.autor.pk).exists())

    def test_excluir_usuario_responsavel_vira_set_null(self):
        responsavel = Usuario.objects.create(nome="Resp", email="r@x.com", cargo="Dev")
        self.tarefa.responsavel = responsavel
        self.tarefa.save()
        response = self.client.delete(f"/api/usuarios/{responsavel.pk}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.tarefa.refresh_from_db()
        self.assertIsNone(self.tarefa.responsavel)


class ComentarioRotaPropriaTests(APITestCase):
    def setUp(self):
        quadro = Quadro.objects.create(nome="Q")
        self.autor = Usuario.objects.create(nome="Ana", email="ana@x.com", cargo="Dev")
        prazo = timezone.localdate()
        self.t1 = Tarefa.objects.create(titulo="T1", quadro=quadro, prazo=prazo)
        self.t2 = Tarefa.objects.create(titulo="T2", quadro=quadro, prazo=prazo)

    def criar(self, tarefa, texto="Olá"):
        return self.client.post(
            "/api/comentarios/",
            {"tarefa": tarefa.pk, "autor": self.autor.pk, "texto": texto},
            format="json",
        )

    def test_criar_e_filtrar_por_tarefa(self):
        self.assertEqual(self.criar(self.t1).status_code, status.HTTP_201_CREATED)
        self.criar(self.t2)
        lista = self.client.get(f"/api/comentarios/?tarefa={self.t1.pk}")
        self.assertEqual(len(lista.data), 1)
        self.assertEqual(lista.data[0]["autor_nome"], "Ana")
        self.assertEqual(len(self.client.get("/api/comentarios/").data), 2)

    def test_comentario_vazio_retorna_400(self):
        self.assertEqual(self.criar(self.t1, "   ").status_code, status.HTTP_400_BAD_REQUEST)

    def test_editar_marca_como_editado(self):
        url = f"/api/comentarios/{self.criar(self.t1).data['id']}/"
        response = self.client.patch(url, {"texto": "Novo"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["editado"])

    def test_nao_permite_mover_para_outra_tarefa(self):
        url = f"/api/comentarios/{self.criar(self.t1).data['id']}/"
        response = self.client.patch(url, {"tarefa": self.t2.pk}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_excluir_e_404_depois(self):
        url = f"/api/comentarios/{self.criar(self.t1).data['id']}/"
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)

    def test_filtro_invalido_retorna_400(self):
        self.assertEqual(
            self.client.get("/api/comentarios/?tarefa=x").status_code,
            status.HTTP_400_BAD_REQUEST,
        )
