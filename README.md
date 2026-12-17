# Kanban API — Django REST Framework

API REST e interface web para gerenciamento de tarefas em um quadro Kanban.

## Sobre o projeto

O sistema permite organizar tarefas em três etapas:

- A fazer
- Fazendo
- Feito

Desenvolvido com Python, Django e Django REST Framework.

## Tecnologias

- Python 3.13 e Django 5.2
- Django REST Framework
- MySQL 8.0 (em container Docker)
- Docker e Docker Compose
- HTML, CSS e JavaScript (interface Kanban)
- Postman

## Funcionalidades

- Cadastro, listagem, detalhe, atualização (PUT e PATCH) e exclusão de tarefas.
- Filtros por status, prioridade, responsável e quadro.
- Movimentação de tarefas entre colunas, com regra de negócio na última coluna.
- Resumo quantitativo das tarefas por status.
- Quadros e usuários (consulta pela API) vinculados às tarefas por chave estrangeira.
- Comentários, checklist, notificações e duplicação de tarefas.
- Painel administrativo (Django Admin) com filtros e busca.
- Interface web Kanban.
-  Janela de detalhes da tarefa aberta com duplo clique e opção para duplicá-la.
- Selos coloridos para indicar prazos atrasados, de hoje ou futuros.
- Notificações de criação, edição, movimentação e duplicação de tarefas, além de comentários e alterações no checklist.

## Estrutura do projeto

```text
kanban-api-django/
│
├── config/                     # settings, urls, wsgi/asgi
├── tarefas/
│   ├── migrations/
│   ├── static/ e templates/    # interface Kanban
│   ├── admin.py
│   ├── models.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── docker/mysql/init/          # script de permissões do banco de testes
├── docs/
│   ├── kanban-api.postman_collection.json
│   └── prints/                 # prints do DBeaver (ver seção "Banco de dados")
│
├── .env.example                # modelo de variáveis de ambiente
├── docker-compose.yml          # serviço "db" (MySQL 8.0)
├── manage.py
├── requirements.txt
└── README.md
```

## Como executar o projeto (do zero)

Pré-requisitos: **Git**, **Python 3.13** e **Docker Desktop** (no Windows, com WSL 2 ativado).

### 1. Clonar o repositório

```bash
git clone https://github.com/eddmgs/kanban-api-django.git
cd kanban-api-django
```

### 2. Criar o arquivo `.env`

O `.env` guarda as credenciais do banco e **não é versionado**. Copie o modelo e troque as senhas:

```powershell
Copy-Item .env.example .env     # Windows (PowerShell)
```
```bash
cp .env.example .env            # Linux/macOS
```

Não deixe espaços ao redor do `=` nas linhas do `.env`.

### 3. Subir o banco MySQL com Docker

Abra o Docker Desktop, espere o "Engine running" e rode:

```bash
docker compose up -d
docker compose ps
```

Aguarde o serviço `db` aparecer como **`healthy`** (leva de 20 a 40 segundos na primeira vez).

### 4. Criar e ativar o ambiente virtual

```powershell
py -3.13 -m venv venv
venv\Scripts\Activate.ps1       # Windows (PowerShell)
```
```bash
python -m venv venv
source venv/bin/activate        # Linux/macOS
```

### 5. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 6. Aplicar as migrations

```bash
python manage.py migrate
```
A migration `0002` preserva os nomes dos responsáveis que estavam salvos como texto nas tarefas antigas, convertendo-os em registros de usuário.

Depois do `migrate`, as tabelas aparecem no DBeaver em `MySQL@localhost > kanban > Tabelas` (as `auth_*` e `django_*` são do Django; as `tarefas_*` são do projeto):

![Tabelas criadas no MySQL, vistas no DBeaver](imagens/dbeaver-tabelas.png)

### 6.1. Carregar dados iniciais (opcional)

```bash
python manage.py loaddata tarefas/dados_iniciais.json
```

### 7. Criar o superusuário (acesso ao `/admin/`)

```bash
python manage.py createsuperuser
```

O comando pergunta usuário, e-mail e senha de forma interativa. A senha **não** é gravada em nenhum arquivo do projeto.

### 8. Executar o servidor

```bash
python manage.py runserver
```

- Interface Kanban: http://127.0.0.1:8000/
- API: http://127.0.0.1:8000/api/
- Admin: http://127.0.0.1:8000/admin/

### Observações

- **Se trocar as senhas do `.env` depois de criar o banco**, recrie o volume: `docker compose down -v` e depois `docker compose up -d`. O MySQL só lê as senhas na primeira criação.
- **Django 5.2 com MySQL 8.0:** versões mais novas do Django (6.x) exigem MySQL 8.4 ou superior.
- **Windows:** se o PowerShell bloquear o `Activate.ps1`, rode uma vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

### Comandos úteis

```bash
python manage.py test                    # roda os testes (o banco precisa estar no ar)
python manage.py makemigrations --check  # não deve acusar mudanças pendentes
docker compose down                      # para o banco (os dados continuam no volume)
docker compose down -v                   # para o banco e APAGA os dados
```

## Banco de dados (MySQL + DBeaver)

O banco roda no container `kanban_mysql` (imagem `mysql:8.0`, charset `utf8mb4`, volume nomeado `mysql_data`). O Django lê as credenciais do `.env`; nenhuma senha fica no código.

### Conectar pelo DBeaver

1. Em **Database > New Database Connection**, escolha **MySQL**.
2. Preencha com os valores do seu `.env`:

| Campo | Valor |
|---|---|
| Server Host | `localhost` (ou `127.0.0.1`) |
| Port | `3306` (ou o valor de `DB_PORT`) |
| Database | `kanban` (valor de `DB_NAME`) |
| Username | `kanban_user` (valor de `DB_USER`) |
| Password | o valor de `DB_PASSWORD` |

3. Se aparecer o erro **"Public Key Retrieval is not allowed"**, abra a aba **Driver properties** e defina `allowPublicKeyRetrieval = true` (e `useSSL = false` em ambiente local).
4. Clique em **Test Connection** e depois em **Finish**.

**Teste de conexão no DBeaver:**

![Conexão no DBeaver](imagens/dbeaver-conexao.png)


## Diagrama ER

Diagrama gerado pelo DBeaver a partir do banco real (`Tabelas > Ver diagrama`):

![Diagrama das tabelas no DBeaver](imagens/dbeaver-diagrama.png)

Versão em Mermaid, com os tipos dos campos e o `on_delete` de cada relação:

```mermaid
erDiagram
    QUADRO ||--o{ TAREFA : "possui (PROTECT)"
    USUARIO |o--o{ TAREFA : "e responsavel (SET_NULL)"
    TAREFA ||--o{ COMENTARIO : "recebe (CASCADE)"
    USUARIO ||--o{ COMENTARIO : "escreve (PROTECT)"
    TAREFA ||--o{ ITEM_CHECKLIST : "tem (CASCADE)"
    TAREFA ||--o{ NOTIFICACAO : "gera (CASCADE)"

    QUADRO {
        bigint id PK
        varchar nome
        text descricao
        boolean arquivado
        datetime criado_em
    }
    USUARIO {
        bigint id PK
        varchar nome
        varchar email UK
        varchar cargo
        boolean ativo
    }
    TAREFA {
        bigint id PK
        varchar titulo
        text descricao
        bigint quadro_id FK
        bigint responsavel_id FK
        varchar prioridade
        varchar status
        date prazo
        int ordem
        datetime criado_em
    }
    COMENTARIO {
        bigint id PK
        bigint tarefa_id FK
        bigint autor_id FK
        text texto
        datetime criado_em
        boolean editado
        datetime editado_em
    }
    ITEM_CHECKLIST {
        bigint id PK
        bigint tarefa_id FK
        varchar texto
        boolean concluido
        int ordem
        datetime criado_em
    }
    NOTIFICACAO {
        bigint id PK
        bigint tarefa_id FK
        varchar mensagem
        boolean lida
        datetime criado_em
    }
```

## Entidades, relacionamentos e `on_delete`

Entidades novas da Entrega 2: **Quadro**, **Usuário** e **Comentário**. A **Tarefa** é o recurso principal e **ItemChecklist** e **Notificação** são entidades de apoio.

| Entidade | Campos próprios | Relacionamento | `on_delete` | Motivo |
|---|---|---|---|---|
| **Quadro** | `nome`, `descricao`, `arquivado`, `criado_em` | 1 quadro → N tarefas (`related_name="tarefas"`) | `PROTECT` (em `Tarefa.quadro`) | Apagar um quadro não pode destruir silenciosamente as tarefas dele: o banco bloqueia a exclusão enquanto houver tarefas vinculadas. |
| **Usuário** | `nome`, `email` (único), `cargo`, `ativo` | 1 usuário → N tarefas como responsável (`related_name="tarefas"`) | `SET_NULL` (em `Tarefa.responsavel`) | Se a pessoa sai da equipe, a tarefa continua existindo, só fica sem responsável. |
| **Comentário** | `texto`, `criado_em`, `editado`, `editado_em` | N comentários → 1 tarefa (`related_name="comentarios"`) | `CASCADE` (em `Comentario.tarefa`) | Um comentário não faz sentido sem a tarefa; sai junto com ela. |
| | | N comentários → 1 autor (`related_name="comentarios"`) | `PROTECT` (em `Comentario.autor`) | Preserva o histórico: não dá para apagar quem escreveu comentários. |
| **Tarefa** | `titulo`, `descricao`, `prioridade`, `status`, `prazo`, `ordem`, `criado_em` | N tarefas → 1 quadro; N tarefas → 1 responsável (opcional) | ver acima | Recurso principal. Envia e recebe `quadro` e `responsavel` como ids. |
| **ItemChecklist** | `texto`, `concluido`, `ordem`, `criado_em` | N itens → 1 tarefa (`related_name="itens_checklist"`) | `CASCADE` | Item de checklist pertence à tarefa. |
| **Notificação** | `mensagem`, `lida`, `criado_em` | N notificações → 1 tarefa (`related_name="notificacoes"`) | `CASCADE` | O aviso só existe enquanto a tarefa existir. |

**Campo único:** `Usuario.email` (não pode se repetir).

## Endpoints da API

| Método | Endpoint | Descrição | Sucesso |
|---|---|---|---|
| GET | `/api/tarefas/` | Listar tarefas (aceita filtros) | 200 |
| POST | `/api/tarefas/` | Criar tarefa | 201 |
| GET | `/api/tarefas/{id}/` | Detalhar tarefa | 200 |
| PUT | `/api/tarefas/{id}/` | Substituir tarefa | 200 |
| PATCH | `/api/tarefas/{id}/` | Atualizar parcialmente | 200 |
| DELETE | `/api/tarefas/{id}/` | Excluir tarefa | 204 |
| POST | `/api/tarefas/{id}/mover/` | Avançar tarefa para a próxima coluna | 200 |
| POST | `/api/tarefas/{id}/duplicar/` | Duplicar tarefa (com checklist) | 201 |
| GET, POST | `/api/tarefas/{id}/checklist/` | Listar ou adicionar itens do checklist | 200 / 201 |
| PATCH, DELETE | `/api/tarefas/{id}/checklist/{item_id}/` | Alterar ou remover item | 200 / 204 |
| GET, POST | `/api/tarefas/{id}/comentarios/` | Listar ou adicionar comentários da tarefa | 200 / 201 |
| PATCH | `/api/tarefas/{id}/comentarios/{comentario_id}/` | Editar comentário | 200 |
| GET | `/api/tarefas/resumo/` | Resumo por status | 200 |
| GET, PATCH | `/api/notificacoes/` | Listar notificações ou marcá-las como lidas | 200 |
| GET, POST | `/api/quadros/` | Listar quadros (não arquivados) ou criar novo quadro | 200 / 201 |
| GET | `/api/quadros/{id}/` | Detalhar quadro | 200 |
| GET | `/api/usuarios/` | Listar usuários (ativos) | 200 |
| GET | `/api/usuarios/{id}/` | Detalhar usuário | 200 |

### Filtros disponíveis

```text
/api/tarefas/?status=a_fazer
/api/tarefas/?prioridade=alta
/api/tarefas/?responsavel=Ana            (busca pelo nome do responsável)
/api/tarefas/?quadro=1                   (filtro pela chave estrangeira)
```

Os filtros podem ser combinados, por exemplo `/api/tarefas/?quadro=1&status=fazendo&prioridade=alta`.

### Códigos de erro

| Código | Quando acontece |
|---|---|
| 400 | Dados inválidos, id de chave estrangeira inexistente ou mover tarefa que já está em `feito` |
| 404 | Id inexistente na URL |
| 405 | Verbo não permitido na rota (ex.: `PUT /api/tarefas/`, `DELETE /api/quadros/1/`) |

### Exemplos de JSON

**Quadro** — `GET /api/quadros/` (200), um item da lista

```json
{
  "id": 1,
  "nome": "Sprint 1 - API Kanban",
  "descricao": "Entrega 2: banco MySQL.",
  "arquivado": false,
  "criado_em": "2026-12-11T16:54:21.490291-03:00"
}
```

**Usuário** — `GET /api/usuarios/` (200), um item da lista

```json
{
  "id": 1,
  "nome": "Ana Souza",
  "email": "ana.souza@example.com",
  "cargo": "Desenvolvedora",
  "ativo": true
}
```

**Comentário** — `POST /api/tarefas/1/comentarios/` (201). A tarefa vem da URL.

```json
{ "autor": 2, "texto": "Container ficou healthy." }
```

```json
{
  "id": 1,
  "autor": 2,
  "autor_nome": "Bruno Lima",
  "texto": "Container ficou healthy.",
  "criado_em": "2026-12-11T16:54:25.740752-03:00",
  "editado": false,
  "editado_em": null
}
```

**Tarefa com chave estrangeira** — `POST /api/tarefas/` (201). O recurso principal envia e recebe `quadro` e `responsavel` como ids; `quadro_nome` e `responsavel_nome` vêm só na resposta.

```json
{
  "titulo": "Subir o MySQL com Docker",
  "descricao": "Criar docker-compose.yml.",
  "quadro": 1,
  "responsavel": 1,
  "prioridade": "alta",
  "status": "a_fazer",
  "prazo": "2026-12-30",
  "ordem": 1
}
```

```json
{
  "id": 1,
  "titulo": "Subir o MySQL com Docker",
  "descricao": "Criar docker-compose.yml.",
  "quadro": 1,
  "quadro_nome": "Sprint 1 - API Kanban",
  "responsavel": 1,
  "responsavel_nome": "Ana Souza",
  "prioridade": "alta",
  "status": "a_fazer",
  "prazo": "2026-12-30",
  "ordem": 1,
  "criado_em": "2026-12-11T16:54:25.678739-03:00"
}
```

**Resumo** — `GET /api/tarefas/resumo/` (200)

```json
{ "total": 1, "por_status": { "a_fazer": 1, "fazendo": 0, "feito": 0 } }
```

**Erro 400 — id de quadro inexistente** — `POST /api/tarefas/` com `"quadro": 999`

```json
{ "quadro": ["Pk inválido \"999\" - objeto não existe."] }
```

## Testes com Postman

A coleção de requisições está disponível em:

`docs/kanban-api.postman_collection.json`

Para utilizar:

1. Abra o Postman.
2. Importe o arquivo JSON.
3. Configure a variável `base_url` para `http://127.0.0.1:8000`.
4. Execute as requisições com o servidor ativo.

## Testes automatizados

O projeto conta com uma suíte de **21 testes** em `tarefas/tests.py` que validam o ciclo completo do CRUD (`GET`, `POST`, `PUT`, `PATCH` e `DELETE`), regras de negócio (tamanho mínimo de título, validação de prazo apenas na criação e avanço de status), filtros, resumo e respostas de erro (`400`, `404` e `405`).

Execute:

```bash
python manage.py test
```


## Como contribuir

1. Faça um fork ou clone do repositório.
2. Crie uma branch para sua alteração.
3. Implemente e teste sua contribuição.
4. Faça um commit com uma mensagem descritiva.
5. Abra um Pull Request para revisão.

## Equipe — Grupo 19

| Integrante | Papel no Projeto | GitHub | Redes |
| :--- | :--- | :--- | :--- |
| **Douglas dos Santos Silva** | **Líder / Modelagem, Regras de Negócio e Testes:** Criação das entidades `Quadro`, `Usuario` e `Comentario`, registro no `admin.py`, regra de bloqueio de status concluído, testes de `PUT`, `PATCH`, `DELETE` e `405`, modal `+ Novo Quadro` e documentação. | [DouglasS-Silva](https://github.com/DouglasS-Silva) | [LinkedIn](https://www.linkedin.com/in/douglas-silva-dss/) · [@douglas_stsv](https://www.instagram.com/douglas_stsv/) |
| **Edson Domingos Nascimento Filho** | **Infraestrutura, Banco de Dados e Arquitetura Base:** Estrutura inicial do projeto Django/DRF, configuração do MySQL 8.0 no Docker (`docker-compose`), diagrama ER, interface base e modo escuro. | — | [LinkedIn](www.linkedin.com/in/edson-dn-filho) · [@eddmgs](https://www.instagram.com/eddmgs/) |
| **Miguel Artur da Conceição dos Santos** | **Refatoração e Documentação (Entrega 1):** Limpeza de imports duplicados, organização inicial do código e revisão de estrutura/links no `README.md`. | [zMandias](https://github.com/zMandias) | [@m_arturr](https://www.instagram.com/m_arturr/) |
| **Caio Breno dos Santos Silva** | **Full Stack (Endpoints da Entrega 2, Interface Kanban e Testes):** Implementação de checklist, notificações, rotas de quadros e usuários, duplicação de tarefas, arrastar e soltar (*drag-and-drop*), estilização dos cards, coleção Postman e testes automatizados. | [Miaguinha](https://github.com/Miaguinha) | — |
| **Andrew Gabriel Bastos Costa Vieira** | **Ordenação, Dados Iniciais e Ambiente:** Implementação do filtro de ordenação (`OrderingFilter`), carga de dados iniciais (`loaddata`), `.env.example` e `.gitignore`. | [andrewgaabriel1](https://github.com/andrewgaabriel1) | [@and.afteryz](https://www.instagram.com/and.afteryz) |


---

Projeto desenvolvido como atividade colaborativa de desenvolvimento de API REST.
