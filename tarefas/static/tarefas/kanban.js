
const API_URL = "/api/tarefas/";
const API_HEADERS = () => ({
    "Content-Type": "application/json",
    "X-CSRFToken": obterCSRFToken()
});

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
const modalDetalhes = document.getElementById("modal-detalhes");

// Armazena a tarefa selecionada pelo usuário
let tarefaSelecionada = null;

function notificar(mensagem) {
    const toast = document.createElement("div");
    toast.className = "toast";
    toast.textContent = mensagem;
    document.body.appendChild(toast);
    window.setTimeout(() => toast.remove(), 3200);
}

async function requisicaoAPI(url, opcoes = {}) {
    const resposta = await fetch(url, {
        ...opcoes,
        headers: { ...API_HEADERS(), ...(opcoes.headers || {}) }
    });

    if (!resposta.ok) {
        let mensagem = `Erro HTTP: ${resposta.status}`;
        try {
            const erro = await resposta.json();
            mensagem = Object.values(erro).flat().join(" ") || mensagem;
        } catch (erroJSON) {
            console.error("Não foi possível ler a resposta de erro:", erroJSON);
        }
        throw new Error(mensagem);
    }

    return resposta.status === 204 ? null : resposta.json();
}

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
        selecionarQuadroDoFiltro();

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

async function abrirFormularioEdicao(tarefa) {
    if (!tarefa) {
        return;
    }

    await carregarOpcoes();

    const campoResponsavel = document.getElementById("editar-responsavel");
    if (
        tarefa.responsavel &&
        !Array.from(campoResponsavel.options).some(
            (opcao) => opcao.value === String(tarefa.responsavel)
        )
    ) {
        campoResponsavel.add(
            new Option(`${tarefa.responsavel_nome} (inativo)`, tarefa.responsavel)
        );
    }

    const campoQuadro = document.getElementById("editar-quadro");
    if (
        !Array.from(campoQuadro.options).some(
            (opcao) => opcao.value === String(tarefa.quadro)
        )
    ) {
        const sufixo = tarefa.quadro_arquivado ? " (arquivado)" : " (indisponível)";
        campoQuadro.add(new Option(`${tarefa.quadro_nome}${sufixo}`, tarefa.quadro));
    }

    areaEdicao.style.display = "block";
    areaNovaTarefa.style.display = "none";

    document.getElementById("editar-id").value = tarefa.id;
    document.getElementById("editar-titulo").value = tarefa.titulo;

    document.getElementById("editar-descricao").value =
        tarefa.descricao || "";

    document.getElementById("editar-responsavel").value =
        tarefa.responsavel || "";

    document.getElementById("editar-quadro").value = tarefa.quadro;

    document.getElementById("editar-prioridade").value =
        tarefa.prioridade;

    const campoStatus = document.getElementById("editar-status");
    campoStatus.value = tarefa.status;
    // Mantém o mesmo comportamento de bloqueio da API
    campoStatus.disabled = tarefa.status === "feito";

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
        abrirFormularioEdicao(tarefaSelecionada).catch((erro) => {
            notificar(erro.message);
        });
    }
});

// ========================================
// 7. CRIAR CARTÃO DE TAREFA
// ========================================

function criarSeloPrazo(tarefa) {
    const selo = document.createElement("span");
    selo.classList.add("selo-prazo");

    if (!tarefa.prazo) {
        selo.classList.add("prazo-sem-data");
        selo.textContent = "Sem prazo";
        return selo;
    }

    const hoje = new Date();
    hoje.setHours(0, 0, 0, 0);
    const prazo = new Date(`${tarefa.prazo}T00:00:00`);

    if (tarefa.status === "feito") {
        selo.classList.add("prazo-concluido");
        selo.textContent = `Concluída · ${prazo.toLocaleDateString("pt-BR")}`;
    } else if (prazo < hoje) {
        selo.classList.add("prazo-atrasado");
        selo.textContent = `Atrasada · ${prazo.toLocaleDateString("pt-BR")}`;
    } else if (prazo.getTime() === hoje.getTime()) {
        selo.classList.add("prazo-hoje");
        selo.textContent = "Vence hoje";
    } else {
        selo.classList.add("prazo-em-dia");
        selo.textContent = `Prazo · ${prazo.toLocaleDateString("pt-BR")}`;
    }

    return selo;
}

function criarCartao(tarefa) {
    const cartao = document.createElement("div");
    cartao.classList.add("tarefa");
    cartao.classList.add(`prioridade-${tarefa.prioridade}`);

    const titulo = document.createElement("h3");
    titulo.textContent = tarefa.titulo;

    const descricao = document.createElement("p");
    descricao.textContent = tarefa.descricao || "Sem descrição.";

    const responsavel = document.createElement("p");
    responsavel.textContent =
        `Responsável: ${tarefa.responsavel_nome || "Não definido"} · Quadro: ${tarefa.quadro_nome}`;

    const prioridade = document.createElement("p");
    prioridade.textContent =
        `Prioridade: ${tarefa.prioridade}`;

    const prazo = document.createElement("p");
    prazo.textContent =
        `Prazo: ${tarefa.prazo || "Não definido"}`;

    const seloPrazo = criarSeloPrazo(tarefa);
    const seloPrioridade = document.createElement("span");
    seloPrioridade.className = "selo-prioridade";
    seloPrioridade.textContent = `Prioridade ${tarefa.prioridade}`;

    cartao.appendChild(titulo);
    cartao.appendChild(descricao);
    cartao.appendChild(responsavel);
    cartao.appendChild(prioridade);
    cartao.appendChild(prazo);
    cartao.appendChild(seloPrazo);
    cartao.appendChild(seloPrioridade);

    // Configura o cartão para arrastar (a API bloqueia e notifica se já estiver concluída)
    cartao.draggable = true;

    let temporizadorArraste = null;

    cartao.addEventListener("dragstart", (evento) => {
        evento.dataTransfer.setData("text/plain", String(tarefa.id));
        evento.dataTransfer.effectAllowed = "move";

        cartao.classList.add("arrastando");
        temporizadorArraste = window.setTimeout(() => {
            cartao.classList.remove("arrastando");
            cartao.classList.add("arrastando-origem");
        }, 0);
    });

    cartao.addEventListener("dragend", () => {
        window.clearTimeout(temporizadorArraste);
        cartao.classList.remove("arrastando", "arrastando-origem");
    });

    // Seleciona o cartão ao clicar
    cartao.addEventListener("click", () => {
        selecionarTarefa(tarefa, cartao);
    });

    cartao.addEventListener("dblclick", (evento) => {
        if (evento.target.closest("button")) return;
        abrirDetalhes(tarefa);
    });

    const botaoDuplicar = document.createElement("button");
    botaoDuplicar.type = "button";
    botaoDuplicar.textContent = "Duplicar";
    botaoDuplicar.classList.add("botao-duplicar");
    let ultimoCliqueDuplicar = 0;
    botaoDuplicar.addEventListener("click", async (evento) => {
        evento.stopPropagation();
        const agora = Date.now();
        if (agora - ultimoCliqueDuplicar < 400) return;
        ultimoCliqueDuplicar = agora;
        try {
            await requisicaoAPI(`${API_URL}${tarefa.id}/duplicar/`, {
                method: "POST"
            });
            await carregarTarefas();
            await carregarNotificacoes();
            notificar("Tarefa duplicada.");
        } catch (erro) {
            notificar(erro.message);
        }
    });
    botaoDuplicar.addEventListener("dblclick", (evento) => {
        evento.stopPropagation();
    });

    // Cria o botão de exclusão
    const botaoExcluir = document.createElement("button");

    botaoExcluir.textContent = "Excluir";
    botaoExcluir.classList.add("botao-excluir");

    botaoExcluir.addEventListener("click", (evento) => {
        evento.stopPropagation();

        excluirTarefa(tarefa.id);
    });
    botaoExcluir.addEventListener("dblclick", (evento) => {
        evento.stopPropagation();
    });

    cartao.appendChild(botaoDuplicar);
    cartao.appendChild(botaoExcluir);

    return cartao;
}

// ========================================
// 7.1 DETALHES, CHECKLIST E COMENTÁRIOS
// ========================================

async function abrirDetalhes(tarefa) {
    tarefaSelecionada = tarefa;
    document.getElementById("detalhe-titulo").textContent = tarefa.titulo;
    document.getElementById("detalhe-descricao").textContent =
        tarefa.descricao || "Sem descrição.";
    document.getElementById("detalhe-responsavel").textContent =
        `Responsável: ${tarefa.responsavel_nome || "Não definido"} · Quadro: ${tarefa.quadro_nome}`;
    document.getElementById("detalhe-prazo").textContent =
        `Prazo: ${tarefa.prazo || "Não definido"}`;
    document.getElementById("detalhe-prioridade").textContent =
        `Prioridade: ${tarefa.prioridade}`;

    modalDetalhes.showModal();
    try {
        await Promise.all([carregarChecklist(), carregarComentarios()]);
    } catch (erro) {
        notificar(erro.message);
    }
}

async function carregarChecklist() {
    const itens = await requisicaoAPI(
        `${API_URL}${tarefaSelecionada.id}/checklist/`
    );
    const lista = document.getElementById("lista-checklist");
    lista.replaceChildren();

    itens.forEach((item) => {
        const linha = document.createElement("li");
        const rotulo = document.createElement("label");
        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.checked = item.concluido;
        checkbox.addEventListener("change", async () => {
            try {
                await requisicaoAPI(
                    `${API_URL}${tarefaSelecionada.id}/checklist/${item.id}/`,
                    {
                        method: "PATCH",
                        body: JSON.stringify({ concluido: checkbox.checked })
                    }
                );
                await carregarNotificacoes();
            } catch (erro) {
                notificar(erro.message);
            }
        });
        const texto = document.createElement("span");
        texto.textContent = item.texto;
        rotulo.append(checkbox, texto);
        linha.appendChild(rotulo);

        const remover = document.createElement("button");
        remover.type = "button";
        remover.textContent = "Remover";
        remover.addEventListener("click", async () => {
            try {
                await requisicaoAPI(
                    `${API_URL}${tarefaSelecionada.id}/checklist/${item.id}/`,
                    { method: "DELETE" }
                );
                await carregarChecklist();
            } catch (erro) {
                notificar(erro.message);
            }
        });
        linha.appendChild(remover);
        lista.appendChild(linha);
    });
}

async function carregarComentarios() {
    const comentarios = await requisicaoAPI(
        `${API_URL}${tarefaSelecionada.id}/comentarios/`
    );
    const lista = document.getElementById("lista-comentarios");
    lista.replaceChildren();

    comentarios.forEach((comentario) => {
        const linha = document.createElement("li");
        const texto = document.createElement("p");
        texto.textContent = comentario.texto;
        const meta = document.createElement("small");
        meta.textContent = `${comentario.autor_nome} · ${new Date(comentario.criado_em).toLocaleString("pt-BR")}${comentario.editado ? " · Editado" : ""}`;
        linha.append(texto, meta);

        const editar = document.createElement("button");
        editar.type = "button";
        editar.textContent = "Editar";
        editar.addEventListener("click", async () => {
            const textoNovo = prompt("Editar comentário:", comentario.texto);
            if (textoNovo === null || !textoNovo.trim()) return;
            try {
                await requisicaoAPI(
                    `${API_URL}${tarefaSelecionada.id}/comentarios/${comentario.id}/`,
                    { method: "PATCH", body: JSON.stringify({ texto: textoNovo }) }
                );
                await carregarComentarios();
                await carregarNotificacoes();
                notificar("Comentário editado.");
            } catch (erro) {
                notificar(erro.message);
            }
        });
        linha.appendChild(editar);
        lista.appendChild(linha);
    });
}

document.getElementById("fechar-detalhes").addEventListener("click", () => {
    modalDetalhes.close();
});

document.getElementById("form-checklist").addEventListener("submit", async (evento) => {
    evento.preventDefault();
    const campo = document.getElementById("novo-item-checklist");
    try {
        await requisicaoAPI(`${API_URL}${tarefaSelecionada.id}/checklist/`, {
            method: "POST",
            body: JSON.stringify({ texto: campo.value })
        });
        campo.value = "";
        await carregarChecklist();
        await carregarNotificacoes();
        notificar("Item adicionado ao checklist.");
    } catch (erro) {
        notificar(erro.message);
    }
});

document.getElementById("form-comentario").addEventListener("submit", async (evento) => {
    evento.preventDefault();
    try {
        await requisicaoAPI(`${API_URL}${tarefaSelecionada.id}/comentarios/`, {
            method: "POST",
            body: JSON.stringify({
                autor: document.getElementById("autor-comentario").value,
                texto: document.getElementById("texto-comentario").value
            })
        });
        document.getElementById("texto-comentario").value = "";
        await carregarComentarios();
        await carregarNotificacoes();
        notificar("Comentário adicionado.");
    } catch (erro) {
        notificar(erro.message);
    }
});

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

const filtroQuadro = document.getElementById("filtro-quadro");
const CHAVE_QUADRO_ATIVO = "quadro-ativo-kanban";

function selecionarQuadroDoFiltro() {
    if (filtroQuadro && filtroQuadro.value) {
        document.getElementById("quadro").value = filtroQuadro.value;
    }
}

async function carregarTarefas() {
    try {
        const url = filtroQuadro && filtroQuadro.value
            ? `${API_URL}?quadro=${filtroQuadro.value}`
            : API_URL;
        const tarefas = await requisicaoAPI(url);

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
        notificar(erro.message);
    }
}

if (filtroQuadro) {
    filtroQuadro.addEventListener("change", () => {
        if (filtroQuadro.value) {
            localStorage.setItem(CHAVE_QUADRO_ATIVO, filtroQuadro.value);
        } else {
            localStorage.removeItem(CHAVE_QUADRO_ATIVO);
        }
        carregarTarefas();
    });
}


// ========================================
// 10. CADASTRAR NOVA TAREFA (POST)
// ========================================

formulario.addEventListener("submit", async (evento) => {
    evento.preventDefault();

    const novaTarefa = {
        titulo: document.getElementById("titulo").value,
        descricao: document.getElementById("descricao").value,
        quadro: document.getElementById("quadro").value,
        responsavel: document.getElementById("responsavel").value || null,
        prioridade: document.getElementById("prioridade").value,
        status: document.getElementById("status").value,
        prazo: document.getElementById("prazo").value || null
    };

    try {
        await requisicaoAPI(API_URL, {
            method: "POST",
            body: JSON.stringify(novaTarefa)
        });

        formulario.reset();
        selecionarQuadroDoFiltro();

        areaNovaTarefa.style.display = "none";

        await carregarTarefas();

        await carregarNotificacoes();
        notificar("Tarefa cadastrada com sucesso!");

    } catch (erro) {
        console.error("Erro na comunicação com a API:", erro);
        notificar(erro.message);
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
        quadro: document.getElementById("editar-quadro").value,
        responsavel: document.getElementById("editar-responsavel").value || null,
        prioridade: document.getElementById("editar-prioridade").value,
        status: document.getElementById("editar-status").value,
        prazo: document.getElementById("editar-prazo").value || null
    };

    try {
        await requisicaoAPI(`${API_URL}${id}/`, {
            method: "PATCH",
            body: JSON.stringify(tarefaAtualizada)
        });

        formularioEdicao.reset();

        areaEdicao.style.display = "none";

        await carregarTarefas();
        await carregarNotificacoes();

        notificar("Tarefa atualizada com sucesso!");

    } catch (erro) {
        console.error("Erro na comunicação com a API:", erro);
        notificar(erro.message);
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
        await requisicaoAPI(`${API_URL}${id}/`, { method: "DELETE" });

        console.log("Tarefa excluída:", id);

        await carregarTarefas();
        await carregarNotificacoes();
        notificar("Tarefa excluída com sucesso!");

    } catch (erro) {
        console.error("Erro ao excluir tarefa:", erro);
        notificar(erro.message);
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
        await requisicaoAPI(`${API_URL}${id}/`, {
            method: "PATCH",
            body: JSON.stringify({ status: novoStatus })
        });
        await carregarTarefas();
        await carregarNotificacoes();

    } catch (erro) {
        console.error("Erro ao mover tarefa:", erro);
        notificar(erro.message);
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
// 18. CARREGAR QUADROS E USUÁRIOS
// ========================================

async function carregarOpcoes() {
    try {
        const [quadros, usuarios] = await Promise.all([
            requisicaoAPI("/api/quadros/"),
            requisicaoAPI("/api/usuarios/")
        ]);

        [
            document.getElementById("quadro"),
            document.getElementById("editar-quadro")
        ].forEach((select) => {
            const valorAtual = select.value;
            select.replaceChildren();
            quadros.forEach((quadro) => {
                select.add(new Option(quadro.nome, quadro.id));
            });
            if (valorAtual) select.value = valorAtual;
        });

        const selectFiltroQuadro = document.getElementById("filtro-quadro");
        if (selectFiltroQuadro) {
            const quadroSalvo = localStorage.getItem(CHAVE_QUADRO_ATIVO) || "";
            const quadroAtual = selectFiltroQuadro.value || quadroSalvo;
            selectFiltroQuadro.replaceChildren(new Option("Todos os quadros", ""));
            quadros.forEach((quadro) => {
                selectFiltroQuadro.add(new Option(quadro.nome, quadro.id));
            });

            // Só restaura se o quadro ainda existir (pode ter sido arquivado)
            const quadroExiste = quadros.some(
                (quadro) => String(quadro.id) === quadroAtual
            );
            selectFiltroQuadro.value = quadroExiste ? quadroAtual : "";
            if (!quadroExiste && quadroSalvo) {
                localStorage.removeItem(CHAVE_QUADRO_ATIVO);
            }
        }


        [
            document.getElementById("responsavel"),
            document.getElementById("editar-responsavel")
        ].forEach((select) => {
            const valorAtual = select.value;
            select.replaceChildren(new Option("Sem responsável", ""));
            usuarios.forEach((usuario) => {
                select.add(new Option(usuario.nome, usuario.id));
            });
            if (valorAtual) select.value = valorAtual;
        });

        // Evita duplicar autores ao reabrir edição
        const autor = document.getElementById("autor-comentario");
        const autorAtual = autor.value;
        autor.replaceChildren(new Option("Selecione seu usuário", ""));
        usuarios.forEach((usuario) => {
            autor.add(new Option(usuario.nome, usuario.id));
        });
        if (autorAtual) autor.value = autorAtual;
    } catch (erro) {
        console.error("Erro ao carregar quadros e usuários:", erro);
        notificar("Cadastre um quadro e usuários ativos pelo admin.");
    }
}

// ========================================
// 18.1 CRIAÇÃO RÁPIDA DE QUADRO
// ========================================

const modalNovoQuadro = document.getElementById("modal-novo-quadro");
const formNovoQuadro = document.getElementById("form-novo-quadro");
const campoNomeNovoQuadro = document.getElementById("nome-novo-quadro");
const erroNovoQuadro = document.getElementById("erro-novo-quadro");

function mostrarErroNovoQuadro(mensagem) {
    erroNovoQuadro.textContent = mensagem || "";
    erroNovoQuadro.hidden = !mensagem;
}

document.getElementById("abrir-novo-quadro").addEventListener("click", () => {
    formNovoQuadro.reset();
    mostrarErroNovoQuadro("");
    modalNovoQuadro.showModal();
    campoNomeNovoQuadro.focus();
});

document.getElementById("fechar-novo-quadro").addEventListener("click", () => {
    modalNovoQuadro.close();
});

formNovoQuadro.addEventListener("submit", async (evento) => {
    evento.preventDefault();

    const botaoCriar = formNovoQuadro.querySelector("button[type='submit']");
    botaoCriar.disabled = true;
    mostrarErroNovoQuadro("");

    try {
        const quadro = await requisicaoAPI("/api/quadros/", {
            method: "POST",
            body: JSON.stringify({ nome: campoNomeNovoQuadro.value.trim() })
        });

        // Inclui o novo quadro nas listas, sem recarregar nada da página
        ["quadro", "editar-quadro"].forEach((id) => {
            document.getElementById(id).add(new Option(quadro.nome, quadro.id));
        });
        document.getElementById("quadro").value = String(quadro.id);
        if (filtroQuadro) {
            filtroQuadro.add(new Option(quadro.nome, quadro.id));
        }

        modalNovoQuadro.close();
        notificar(`Quadro "${quadro.nome}" criado.`);
    } catch (erro) {
        mostrarErroNovoQuadro(erro.message);
    } finally {
        botaoCriar.disabled = false;
    }
});

// ========================================
// 19. NOTIFICAÇÕES
// ========================================

// true  = marca tudo como lido assim que o painel é aberto
// false = só marca quando o usuário clica em "Marcar todas como lidas"
const MARCAR_LIDAS_AO_ABRIR = false;

const painelNotificacoes = document.getElementById("painel-notificacoes");
const botaoMarcarLidas = document.getElementById("marcar-notificacoes-lidas");

// Notificações ainda não lidas, conforme a última resposta da API
let notificacoesPendentes = [];

async function carregarNotificacoes() {
    try {
        const notificacoes = await requisicaoAPI("/api/notificacoes/");
        notificacoesPendentes = notificacoes.filter((item) => !item.lida);

        const contador = document.getElementById("contador-notificacoes");
        contador.textContent = notificacoesPendentes.length
            ? `(${notificacoesPendentes.length})`
            : "";
        botaoMarcarLidas.disabled = notificacoesPendentes.length === 0;

        const lista = document.getElementById("lista-notificacoes");
        lista.replaceChildren();
        notificacoes.forEach((item) => {
            const linha = document.createElement("li");
            linha.classList.toggle("nao-lida", !item.lida);
            linha.textContent = `${item.mensagem} · ${new Date(item.criado_em).toLocaleString("pt-BR")}`;
            lista.appendChild(linha);
        });
    } catch (erro) {
        console.error("Erro ao carregar notificações:", erro);
    }
}

async function marcarTodasComoLidas() {
    if (!notificacoesPendentes.length) return;

    try {
        await requisicaoAPI("/api/notificacoes/", {
            method: "PATCH",
            body: JSON.stringify({
                ids: notificacoesPendentes.map((item) => item.id)
            })
        });
        await carregarNotificacoes();
    } catch (erro) {
        notificar(erro.message);
    }
}

botaoMarcarLidas.addEventListener("click", marcarTodasComoLidas);

document.getElementById("abrir-notificacoes").addEventListener("click", async () => {
    painelNotificacoes.hidden = !painelNotificacoes.hidden;
    if (painelNotificacoes.hidden) return;

    await carregarNotificacoes();
    if (MARCAR_LIDAS_AO_ABRIR) {
        await marcarTodasComoLidas();
    }
});

document.getElementById("fechar-notificacoes").addEventListener("click", () => {
    document.getElementById("painel-notificacoes").hidden = true;
});

// ========================================
// 20. CARREGAR TAREFAS AO ABRIR A PÁGINA
// ========================================

// Os quadros chegam primeiro para o filtro salvo valer ao buscar os cards
async function iniciarPagina() {
    await carregarOpcoes();
    carregarTarefas();
    carregarNotificacoes();
}

iniciarPagina();
