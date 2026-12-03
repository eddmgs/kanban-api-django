from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Tarefa


class TarefaAPITests(APITestCase):
    def setUp(self):
        self.payload = {
            "titulo": "Preparar apresentação",
            "descricao": "Revisar a API do quadro.",
            "responsavel": "Ana",
            "prioridade": "alta",
            "status": "a_fazer",
            "prazo": (timezone.localdate() + timedelta(days=7)).isoformat(),
            "ordem": 1,
        }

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
        Tarefa.objects.create(**{**self.payload, "prazo": timezone.localdate() + timedelta(days=7)})
        response = self.client.get("/api/tarefas/?status=a_fazer&prioridade=alta&responsavel=an")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_mover_ate_feito_e_bloquear_avanco(self):
        tarefa = Tarefa.objects.create(
            **{**self.payload, "prazo": timezone.localdate() + timedelta(days=7)}
        )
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
        tarefa = Tarefa.objects.create(
            **{**self.payload, "prazo": timezone.localdate() + timedelta(days=7)}
        )
        novo = {
            **self.payload,
            "titulo": "Apresentação revisada",
            "responsavel": "Bruno",
            "prioridade": "baixa",
            "status": "fazendo",
        }
        response = self.client.put(f"/api/tarefas/{tarefa.pk}/", novo, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        tarefa.refresh_from_db()
        self.assertEqual(tarefa.titulo, "Apresentação revisada")
        self.assertEqual(tarefa.responsavel, "Bruno")
        self.assertEqual(tarefa.prioridade, "baixa")
        self.assertEqual(tarefa.status, "fazendo")

    def test_put_incompleto_retorna_400(self):
        tarefa = Tarefa.objects.create(
            **{**self.payload, "prazo": timezone.localdate() + timedelta(days=7)}
        )
        response = self.client.put(
            f"/api/tarefas/{tarefa.pk}/", {"titulo": "Só o título"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("responsavel", response.data)
        self.assertIn("prazo", response.data)

    def test_put_permite_prazo_passado_na_edicao(self):
        tarefa = Tarefa.objects.create(
            **{**self.payload, "prazo": timezone.localdate() - timedelta(days=3)}
        )
        novo = {**self.payload, "titulo": "Tarefa atrasada", "prazo": tarefa.prazo.isoformat()}
        response = self.client.put(f"/api/tarefas/{tarefa.pk}/", novo, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_patch_altera_apenas_campo_enviado(self):
        tarefa = Tarefa.objects.create(
            **{**self.payload, "prazo": timezone.localdate() + timedelta(days=7)}
        )
        response = self.client.patch(
            f"/api/tarefas/{tarefa.pk}/", {"prioridade": "baixa"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["prioridade"], "baixa")
        tarefa.refresh_from_db()
        self.assertEqual(tarefa.prioridade, "baixa")
        self.assertEqual(tarefa.titulo, self.payload["titulo"])
        self.assertEqual(tarefa.responsavel, self.payload["responsavel"])

    def test_patch_titulo_curto_retorna_400(self):
        tarefa = Tarefa.objects.create(
            **{**self.payload, "prazo": timezone.localdate() + timedelta(days=7)}
        )
        response = self.client.patch(
            f"/api/tarefas/{tarefa.pk}/", {"titulo": "Oi"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        tarefa.refresh_from_db()
        self.assertEqual(tarefa.titulo, self.payload["titulo"])

    def test_delete_remove_tarefa(self):
        tarefa = Tarefa.objects.create(
            **{**self.payload, "prazo": timezone.localdate() + timedelta(days=7)}
        )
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
