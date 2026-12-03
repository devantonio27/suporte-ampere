# AGENTS.md

Instruções para agentes de código (e para quem contribui) neste repositório.

## Antes de qualquer tarefa

1. **Leia o [`CONTEXT.md`](CONTEXT.md).** Ele é a fonte de verdade sobre o estado atual, a etapa em andamento e os próximos passos.
2. **Ao terminar uma tarefa que mude o estado do projeto** (etapa, estrutura, grafo, decisões, pendências), atualize o `CONTEXT.md` no mesmo commit ou em um commit `docs` logo em seguida.
3. Este arquivo (`AGENTS.md`) define **como** trabalhar. O `CONTEXT.md` define **o que** está feito e **o que** falta. Não duplique conteúdo entre os dois.

## Sobre o projeto

Suporte Ampère é um chatbot de suporte ao cliente construído com LangGraph, **para estudo e portfólio**. É uma reconstrução, etapa por etapa, do projeto apresentado na imersão *Arquitetura em Sistemas de IA* (DascIA), de Anwar Hermuche (`anwarhermuche/suporte-ampere`). A Ampère é uma empresa fictícia.

- O código é escrito por mim, não copiado. Siga as decisões de arquitetura do original, mas explique as diferenças.
- Dê crédito ao projeto original quando reaproveitar uma ideia.
- A base de conhecimento (`backend/ampere/conhecimento/`) é fictícia e escrita por mim. Não invente políticas fora dela.

## Como trabalhar comigo

Estou aprendendo os conceitos de engenharia de IA enquanto construo. Por isso:

1. **Um passo de cada vez.** Entregue passos pequenos e espere eu confirmar antes de seguir. Evite respostas longas com várias etapas de uma vez.
2. **Explique o porquê.** Cada conceito novo (reducer, chunking, embeddings, checkpointer, ...) ganha uma explicação curta antes do código.
3. **Mostre o comando de verificação.** Todo passo termina com algo que eu rodo e cujo resultado esperado está descrito.
4. **Seja honesto sobre incertezas.** Se não souber um nome de modelo, limite de API ou comportamento atual de um serviço, diga e mostre como conferir, em vez de chutar.
5. Responda em português do Brasil.

## Ambiente

- Windows com **PowerShell**. Não use `touch`, `cp -r`, `&&` ou heredocs de bash. Use `New-Item`, `Copy-Item`, `;`.
- Python 3.12, gerenciado com **uv**. O projeto Python fica em `backend/`.
- Rode **sempre da raiz** do repositório, porque o `.env` é lido de lá.
- Rode sempre com `uv run --project backend ...`. Rodar `pytest` ou `python` direto usa o Python global e falha.

## Comandos

```powershell
docker compose up -d                                   # Postgres (5439) e Qdrant (6333)
uv sync --project backend                              # instala dependências
uv add --project backend <pacote>                      # adiciona dependência
uv run --project backend pytest backend/tests          # testes rápidos (sem rede)
uv run --project backend pytest backend/tests -m integration -rs   # usa chave real
uv run --project backend ruff check backend --fix
uv run --project backend ruff format backend
```

Antes de cada commit: `ruff check`, `ruff format` e `pytest` passando.

## Arquitetura e convenções

- **Organização por conceito de domínio**, não por camada técnica: `nucleo/`, `grafo/`, `rag/`, e assim por diante. Não crie `services/` ou `controllers/`.
- **Nomes:** domínio em português (`gerar_resposta`, `recuperar_contexto`, `Estado`), termos técnicos em inglês (`retriever`, `embedder`).
- **Modelos por papel**, nunca por nome: `gerador`, `juiz`, `trabalhador`. O código chama `criar_modelo(Papel.X, config)`; o `.env` decide provedor e modelo. Nunca escreva um nome de modelo no código.
- **Fornecedores atrás de interfaces.** Provedores (OpenAI, Groq, Gemini) ficam no dicionário `PROVEDORES` em `nucleo/modelos.py`, com imports preguiçosos. Para adicionar um provedor, escreva uma função e uma linha no dicionário.
- **Injeção de dependência nos nós.** Nós do grafo recebem o modelo ou o serviço por parâmetro e não sabem qual implementação é. Isso os torna testáveis com dublês.
- **Config tipada** em `nucleo/config.py` (pydantic-settings). Só adicione uma variável quando a etapa que a usa chegar.
- **Estado do grafo** usa reducers (`add_messages`) para acrescentar em vez de sobrescrever.
- **Conteúdo de mensagens:** modelos Gemini retornam `content` como lista de blocos, não `str`. Nunca assuma string; extraia o texto com um helper (`nucleo/mensagens.py`).

## Testes

- **Nenhum teste rápido gasta token nem usa rede.** Use `modelos_falsos=True` (`ModeloFalso`).
- Testes que chamam APIs reais levam `@pytest.mark.integration` e ficam fora da execução padrão (`addopts = "-m 'not integration'"`).
- Em testes de `Config`, use `Config(_env_file=None, ...)` para não depender do `.env` de quem roda.
- Testes de integração decidem se pulam pela chave do **provedor configurado**, não por `os.getenv`, que não lê o `.env`.
- Cada comportamento novo nasce com teste. Testes de grafo verificam nós, histórico e resultado.

## Git

- **Conventional Commits** em português, no imperativo, minúsculo e sem ponto final:
  `<tipo>(<escopo>): <descrição>`
- Tipos: `feat`, `fix`, `test`, `docs`, `build`, `ci`, `chore`, `refactor`, `style`, `perf`.
- Escopos: `nucleo`, `grafo`, `rag`, `memoria`, `guardrails`, `api`, `fila`, `evals`, `infra`.
- **Um commit, uma ideia.** Dependências (`build`), código (`feat`), testes (`test`) e formatação (`style`) em commits separados.
- O corpo do commit explica o porquê, não o quê.
- Branch de trabalho: `develop`. O CI roda em push para `main` e `develop` e em pull requests.
- Cada etapa do roadmap fecha com uma tag (`etapa-0`, `etapa-1`, ...) e a atualização do status no README.

## Segurança

- **Nunca** comite `.env` nem imprima chaves de API (em logs, prints ou mensagens). Para conferir se uma chave foi carregada, imprima só `bool(chave)`.
- Chave vazada: revogue no painel do provedor e gere outra.
- O plano gratuito do Gemini pode usar os dados enviados para melhorar produtos do Google. Não envie dados pessoais reais.

## Roadmap

| Etapa | Conteúdo |
|---|---|
| 0 | Fundação: config, fábrica de modelos, testes, CI |
| 1 | Grafo mínimo com LangGraph |
| 2 | RAG: chunking, embeddings locais, Qdrant, busca híbrida, mini-avaliação |
| 3 | Roteador de intenção |
| 4 | Agente com Ações (tool calling) |
| 5 | Humano no circuito (aprovação de reembolso, checkpointer) |
| 6 | Guardrails de entrada e saída |
| 7 | Memória de curto e longo prazo |
| 8 | API assíncrona: FastAPI, fila no Postgres, SSE |
| 9 | Observabilidade com Langfuse |
| 10 | Evals: Recall@5, MRR, juiz calibrado |
| 11 | Frontend |

O status de cada etapa e o próximo passo ficam no [`CONTEXT.md`](CONTEXT.md).

## Experimento "antes e depois do RAG"

A pergunta de referência é `Qual o prazo de reembolso da Ampère?`. A resposta sem RAG (o modelo inventando prazos) está guardada em print para uma publicação. Depois do RAG, a mesma pergunta, o mesmo grafo e o mesmo modelo devem ser usados, para a comparação ser justa. Não altere o código do grafo só para o experimento.
