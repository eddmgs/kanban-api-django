
const API_URL = "/api/tarefas/";

// ========================================
// 1. RECUPERAR TOKEN CSRF
// ========================================

function obterCSRFToken() {
    const cookies = document.cookie.split(";");

    for (let cookie of cookies) {
        cookie = cookie.trim();

        if (cookie.startsWith("csrftoken=")) {
            return cookie.substring("csrftoken=".length);
        }
    }

    return null;
}

// ========================================
// 2. LOCALIZAR ELEMENTOS DA PÁGINA
// ========================================

const colunaAFazer = document.getElementById("a-fazer");
const colunaEmAndamento = document.getElementById("em-andamento");
const colunaConcluido = document.getElementById("concluido");

const formulario = document.getElementById("form-tarefa");
const formularioEdicao = document.getElementById("form-edicao");

const areaNovaTarefa = document.getElementById("area-nova-tarefa");
const areaEdicao = document.getElementById("area-edicao");

const botaoAbrirNovaTarefa =
    document.getElementById("abrir-nova-tarefa");

const botaoAbrirEdicao =
    document.getElementById("abrir-editar-tarefa");

const botaoCancelar = document.getElementById("cancelar-edicao");

// Armazena a tarefa selecionada pelo usuário
let tarefaSelecionada = null;

// ========================================
// 3. ABRIR E FECHAR FORMULÁRIO DE CADASTRO
// ========================================

botaoAbrirNovaTarefa.addEventListener("click", () => {
    const formularioAberto =
        areaNovaTarefa.style.display === "block";

    if (formularioAberto) {
        areaNovaTarefa.style.display = "none";
    } else {
        areaNovaTarefa.style.display = "block";
        areaEdicao.style.display = "none";

        areaNovaTarefa.scrollIntoView({
            behavior: "smooth"
        });
    }
});

// ========================================
// 4. SELECIONAR TAREFA PARA EDIÇÃO
// ========================================

function selecionarTarefa(tarefa, cartao) {
    // Remove a seleção visual dos outros cartões
    document.querySelectorAll(".tarefa").forEach((item) => {
        item.classList.remove("selecionada");
    });

    // Guarda a tarefa selecionada
    tarefaSelecionada = tarefa;

    // Destaca o cartão selecionado
    cartao.classList.add("selecionada");

    // Habilita o botão de edição
    botaoAbrirEdicao.disabled = false;
}

// ========================================
// 5. ABRIR FORMULÁRIO DE EDIÇÃO
// ========================================

function abrirFormularioEdicao(tarefa) {
    if (!tarefa) {
        return;
    }

    areaEdicao.style.display = "block";
    areaNovaTarefa.style.display = "none";

    document.getElementById("editar-id").value = tarefa.id;
    document.getElementById("editar-titulo").value = tarefa.titulo;

    document.getElementById("editar-descricao").value =
        tarefa.descricao || "";

    document.getElementById("editar-responsavel").value =
        tarefa.responsavel || "";

    document.getElementById("editar-prioridade").value =
        tarefa.prioridade;

    document.getElementById("editar-status").value =
        tarefa.status;

    document.getElementById("editar-prazo").value =
        tarefa.prazo || "";

    areaEdicao.scrollIntoView({
        behavior: "smooth"
    });
}

// ========================================
// 6. BOTÃO EDITAR TAREFA
// ========================================

botaoAbrirEdicao.addEventListener("click", () => {
    if (tarefaSelecionada) {
        abrirFormularioEdicao(tarefaSelecionada);
    }
});

// ========================================
// 7. CRIAR CARTÃO DE TAREFA
// ========================================

function criarCartao(tarefa) {
    const cartao = document.createElement("div");
    cartao.classList.add("tarefa");

    const titulo = document.createElement("h3");
    titulo.textContent = tarefa.titulo;

    const descricao = document.createElement("p");
    descricao.textContent = tarefa.descricao || "Sem descrição.";

    const responsavel = document.createElement("p");
    responsavel.textContent =
        `Responsável: ${tarefa.responsavel || "Não definido"}`;

    const prioridade = document.createElement("p");
    prioridade.textContent =
        `Prioridade: ${tarefa.prioridade}`;

    const prazo = document.createElement("p");
    prazo.textContent =
        `Prazo: ${tarefa.prazo || "Não definido"}`;

    cartao.appendChild(titulo);
    cartao.appendChild(descricao);
    cartao.appendChild(responsavel);
    cartao.appendChild(prioridade);
    cartao.appendChild(prazo);

    // Configura o cartão para arrastar
    cartao.draggable = true;

    cartao.addEventListener("dragstart", (evento) => {
        evento.dataTransfer.setData("text/plain", String(tarefa.id));
        evento.dataTransfer.effectAllowed = "move";

        cartao.classList.add("arrastando");
    });

    cartao.addEventListener("dragend", () => {
        cartao.classList.remove("arrastando");
    });

    // Seleciona o cartão ao clicar
    cartao.addEventListener("click", () => {
        selecionarTarefa(tarefa, cartao);
    });

    // Cria o botão de exclusão
    const botaoExcluir = document.createElement("button");

    botaoExcluir.textContent = "Excluir";
    botaoExcluir.classList.add("botao-excluir");

    botaoExcluir.addEventListener("click", (evento) => {
        evento.stopPropagation();

        excluirTarefa(tarefa.id);
    });

    cartao.appendChild(botaoExcluir);

    return cartao;
}

// ========================================
// 8. ADICIONAR TAREFA NA COLUNA CORRETA
// ========================================

function adicionarTarefaNaColuna(tarefa) {
    const cartao = criarCartao(tarefa);

    if (tarefa.status === "a_fazer") {
        colunaAFazer.appendChild(cartao);

    } else if (tarefa.status === "fazendo") {
        colunaEmAndamento.appendChild(cartao);

    } else if (tarefa.status === "feito") {
        colunaConcluido.appendChild(cartao);

    } else {
        console.warn("Status desconhecido:", tarefa.status);
    }
}

// ========================================
// 9. CARREGAR TAREFAS DA API
// ========================================

async function carregarTarefas() {
    try {
        const resposta = await fetch(API_URL);

        if (!resposta.ok) {
            throw new Error(`Erro HTTP: ${resposta.status}`);
        }

        const tarefas = await resposta.json();

        // Limpa as colunas
        colunaAFazer.innerHTML = "";
        colunaEmAndamento.innerHTML = "";
        colunaConcluido.innerHTML = "";

        // Limpa a seleção anterior
        tarefaSelecionada = null;
        botaoAbrirEdicao.disabled = true;

        // Adiciona as tarefas nas colunas
        tarefas.forEach(adicionarTarefaNaColuna);

    } catch (erro) {
        console.error("Erro ao carregar tarefas:", erro);
    }
}

// ========================================
// 10. CADASTRAR NOVA TAREFA (POST)
// ========================================

formulario.addEventListener("submit", async (evento) => {
    evento.preventDefault();

    const novaTarefa = {
        titulo: document.getElementById("titulo").value,
        descricao: document.getElementById("descricao").value,
        responsavel: document.getElementById("responsavel").value,
        prioridade: document.getElementById("prioridade").value,
        status: document.getElementById("status").value,
        prazo: document.getElementById("prazo").value || null
    };

    try {
        const resposta = await fetch(API_URL, {
            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": obterCSRFToken()
            },

            body: JSON.stringify(novaTarefa)
        });

        if (!resposta.ok) {
            const erro = await resposta.json();

            console.error("Erro ao cadastrar tarefa:", erro);

            alert("Não foi possível cadastrar a tarefa.");

            return;
        }

        const tarefaCriada = await resposta.json();

        console.log("Tarefa cadastrada:", tarefaCriada);

        formulario.reset();

        areaNovaTarefa.style.display = "none";

        await carregarTarefas();

        alert("Tarefa cadastrada com sucesso!");

    } catch (erro) {
        console.error("Erro na comunicação com a API:", erro);

        alert("Erro ao conectar com o servidor.");
    }
});

// ========================================
// 11. EDITAR TAREFA (PATCH)
// ========================================

formularioEdicao.addEventListener("submit", async (evento) => {
    evento.preventDefault();

    const id = document.getElementById("editar-id").value;

    const tarefaAtualizada = {
        titulo: document.getElementById("editar-titulo").value,
        descricao: document.getElementById("editar-descricao").value,
        responsavel: document.getElementById("editar-responsavel").value,
        prioridade: document.getElementById("editar-prioridade").value,
        status: document.getElementById("editar-status").value,
        prazo: document.getElementById("editar-prazo").value || null
    };

    try {
        const resposta = await fetch(`${API_URL}${id}/`, {
            method: "PATCH",

            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": obterCSRFToken()
            },

            body: JSON.stringify(tarefaAtualizada)
        });

        if (!resposta.ok) {
            const erro = await resposta.json();

            console.error("Erro ao atualizar tarefa:", erro);

            alert("Não foi possível atualizar a tarefa.");

            return;
        }

        const tarefaSalva = await resposta.json();

        console.log("Tarefa atualizada:", tarefaSalva);

        formularioEdicao.reset();

        areaEdicao.style.display = "none";

        await carregarTarefas();

        alert("Tarefa atualizada com sucesso!");

    } catch (erro) {
        console.error("Erro na comunicação com a API:", erro);

        alert("Erro ao conectar com o servidor.");
    }
});

// ========================================
// 12. CANCELAR EDIÇÃO
// ========================================

botaoCancelar.addEventListener("click", () => {
    formularioEdicao.reset();

    areaEdicao.style.display = "none";
});

// ========================================
// 13. EXCLUIR TAREFA (DELETE)
// ========================================

async function excluirTarefa(id) {
    const confirmar = confirm(
        "Tem certeza de que deseja excluir esta tarefa?"
    );

    if (!confirmar) {
        return;
    }

    try {
        const resposta = await fetch(`${API_URL}${id}/`, {
            method: "DELETE",

            headers: {
                "X-CSRFToken": obterCSRFToken()
            }
        });

        if (!resposta.ok) {
            throw new Error(`Erro HTTP: ${resposta.status}`);
        }

        console.log("Tarefa excluída:", id);

        await carregarTarefas();

        alert("Tarefa excluída com sucesso!");

    } catch (erro) {
        console.error("Erro ao excluir tarefa:", erro);

        alert("Não foi possível excluir a tarefa.");
    }
}

// ========================================
// 14. RELACIONAR COLUNAS E STATUS
// ========================================

const STATUS_POR_COLUNA = {
    "a-fazer": "a_fazer",
    "em-andamento": "fazendo",
    "concluido": "feito"
};

// ========================================
// 15. MOVER TAREFA ENTRE COLUNAS
// ========================================

async function moverTarefaParaStatus(id, novoStatus) {
    try {
        const resposta = await fetch(`${API_URL}${id}/`, {
            method: "PATCH",

            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": obterCSRFToken()
            },

            body: JSON.stringify({ status: novoStatus })
        });

        if (!resposta.ok) {
            throw new Error(`Erro HTTP: ${resposta.status}`);
        }

        await carregarTarefas();

    } catch (erro) {
        console.error("Erro ao mover tarefa:", erro);

        alert("Não foi possível mover a tarefa.");
    }
}

// ========================================
// 16. ARRASTAR E SOLTAR TAREFAS
// ========================================

[colunaAFazer, colunaEmAndamento, colunaConcluido].forEach((lista) => {
    const coluna = lista.closest(".coluna");

    coluna.addEventListener("dragover", (evento) => {
        evento.preventDefault();

        evento.dataTransfer.dropEffect = "move";

        coluna.classList.add("arrastando-sobre");
    });

    coluna.addEventListener("dragleave", (evento) => {
        if (!coluna.contains(evento.relatedTarget)) {
            coluna.classList.remove("arrastando-sobre");
        }
    });

    coluna.addEventListener("drop", (evento) => {
        evento.preventDefault();

        coluna.classList.remove("arrastando-sobre");

        const id = evento.dataTransfer.getData("text/plain");
        const novoStatus = STATUS_POR_COLUNA[lista.id];

        if (id && novoStatus) {
            moverTarefaParaStatus(id, novoStatus);
        }
    });
});

// ========================================
// 17. CONFIGURAR MODO CLARO E MODO ESCURO
// ========================================

const botaoAlternarTema =
    document.getElementById("alternar-tema");

function aplicarTema(tema) {
    document.documentElement.setAttribute("data-tema", tema);

    if (tema === "escuro") {
        botaoAlternarTema.textContent = "Ativar modo claro";
        botaoAlternarTema.setAttribute("aria-pressed", "true");

    } else {
        botaoAlternarTema.textContent = "Ativar modo escuro";
        botaoAlternarTema.setAttribute("aria-pressed", "false");
    }

    localStorage.setItem("tema-kanban", tema);
}

function alternarTema() {
    const temaAtual =
        document.documentElement.getAttribute("data-tema");

    const novoTema =
        temaAtual === "escuro" ? "claro" : "escuro";

    aplicarTema(novoTema);
}

// Recupera a preferência salva
const temaSalvo = localStorage.getItem("tema-kanban");

if (temaSalvo === "escuro") {
    aplicarTema("escuro");
} else {
    aplicarTema("claro");
}

botaoAlternarTema.addEventListener("click", alternarTema);

// ========================================
// 18. CARREGAR TAREFAS AO ABRIR A PÁGINA
// ========================================

carregarTarefas();
