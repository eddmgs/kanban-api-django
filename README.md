
# Kanban API — Django REST Framework

API REST e interface web para gerenciamento de tarefas em um quadro Kanban.

## Sobre o projeto

O sistema permite organizar tarefas em três etapas:

- A fazer
- Fazendo
- Feito

Desenvolvido com Python, Django e Django REST Framework.

## Tecnologias

- Python
- Django
- Django REST Framework
- SQLite
- HTML
- CSS
- JavaScript
- Postman

## Funcionalidades

- Cadastro de tarefas.
- Listagem e detalhamento de tarefas.
- Atualização completa (PUT).
- Atualização parcial (PATCH).
- Exclusão de tarefas.
- Filtros por status, prioridade e responsável.
- Movimentação de tarefas entre colunas.
- Resumo quantitativo das tarefas por status.
- Interface web Kanban.

## Estrutura do projeto

```text
kanban_api_c/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── tarefas/
│   ├── migrations/
│   ├── static/
│   ├── templates/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
│
├── docs/
│   └── kanban-api.postman_collection.json
│
├── postman/
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Como executar o projeto

### 1. Clonar o repositório

```bash
git clone https://github.com/eddmgs/kanban-api-django.git
cd kanban-api-django
```

### 2. Criar o ambiente virtual

```bash
python -m venv venv
```

### 3. Ativar o ambiente virtual

Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```



### 4. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 5. Aplicar as migrations

```bash
python manage.py migrate
```

### 6. Executar o servidor

```bash
python manage.py runserver
```

A aplicação estará disponível em:

http://127.0.0.1:8000/

## Endpoints da API

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/api/tarefas/` | Listar tarefas |
| POST | `/api/tarefas/` | Criar tarefa |
| GET | `/api/tarefas/{id}/` | Detalhar tarefa |
| PUT | `/api/tarefas/{id}/` | Substituir tarefa |
| PATCH | `/api/tarefas/{id}/` | Atualizar parcialmente |
| DELETE | `/api/tarefas/{id}/` | Excluir tarefa |
| POST | `/api/tarefas/{id}/mover/` | Avançar tarefa |
| GET | `/api/tarefas/resumo/` | Resumo por status |

### Filtros disponíveis

Exemplos:

```text
/api/tarefas/?status=a_fazer
/api/tarefas/?prioridade=alta
/api/tarefas/?responsavel=Ana
```

Os filtros podem ser combinados.

## Testes com Postman

A coleção de requisições está disponível em:

`docs/kanban-api.postman_collection.json`

Para utilizar:

1. Abra o Postman.
2. Importe o arquivo JSON.
3. Configure a variável `base_url` para `http://127.0.0.1:8000`.
4. Execute as requisições com o servidor ativo.

## Testes automatizados

O projeto conta com uma suíte de **14 testes unitários** em `tarefas/tests.py` que validam o ciclo completo do CRUD (`GET`, `POST`, `PUT`, `PATCH` e `DELETE`), regras de negócio (tamanho mínimo de título, validação de prazo apenas na criação e avanço de status), filtros, resumo e respostas de erro (`400`, `404` e `405`).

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

## Redes sociais e equipe:

### Edson Domingos Nascimento Filho

- **Instagram:** [@eddmgs](https://www.instagram.com/eddmgs/)
- **GitHub:** [eddmgs](https://github.com/eddmgs)
- **LinkedIn:** [www.linkedin.com/in/edson-dn-filho]


**Caio Breno dos Santos Silva**
- Instagram: [Adicionar perfil]
- GitHub: https://github.com/Miaguinha
- LinkedIn: [Adicionar perfil]

**Douglas dos Santos Silva**
- Instagram: [@douglas_stsv](https://www.instagram.com/douglas_stsv/)
- GitHub: [DouglasS-Silva](https://github.com/DouglasS-Silva)
- LinkedIn: [Douglas dos Santos Silva](https://www.linkedin.com/in/douglas-silva-dss/)

**Miguel Artur da Conceição dos Santos**
- Instagram: [@m_arturr](https://www.instagram.com/m_arturr/)
- GitHub: [zMandias](https://github.com/zMandias)
- LinkedIn: [Adicionar perfil]

**Andrew Gabriel Bastos Costa Vieira**
- Instagram: [@amd.afteryz](https://www.instagram.com/and.afteryz)
- GitHub: [andrewgabriel1](https://github.com/andrewgaabriel1)
- LinkedIn: [Adicionar perfil]

---

Projeto desenvolvido como atividade colaborativa de desenvolvimento de API REST.
