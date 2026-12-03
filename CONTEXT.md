# CONTEXT.md — Direcionamento principal para agentes

> **Leia este arquivo antes de qualquer tarefa** (e o `AGENTS.md`, que define como trabalhar). Ele é a fonte de verdade sobre o estado do projeto e os próximos passos. **Atualize-o ao fim de cada tarefa relevante** (veja "Regras de manutenção").
>
> Última atualização: 2026-12-03 (embedder concluído) · Branch de trabalho: `develop` · Etapa em andamento: **2 (RAG)**

## 1. O que é o projeto

**Suporte Ampère**: chatbot de suporte ao cliente construído passo a passo com **LangGraph**, para estudar engenharia de sistemas de IA (RAG híbrido, memória, guardrails, humano no circuito, observabilidade, evals).

- Projeto de **estudo**. Reconstrução etapa por etapa do sistema da imersão _Arquitetura em Sistemas de IA_ (DascIA), de Anwar Hermuche ([anwarhermuche/suporte-ampere](https://github.com/anwarhermuche/suporte-ampere)).
- O código é escrito pelo dono do repositório (`devantonio27`). As decisões de arquitetura seguem o original; diferenças ficam registradas nas notas de cada etapa.
- "Ampère" é uma empresa fictícia usada como domínio.
- Idioma: **português** (código de domínio, commits, docs, mensagens).

## 2. Stack

Python 3.12 · uv · LangGraph / LangChain · Pydantic Settings · Postgres 16 (porta local 5439) · Qdrant (6333) · pytest · ruff · Docker Compose · GitHub Actions.

Provedores de modelo suportados pela fábrica: **openai, groq, gemini** (o README ainda não cita o Gemini).

## 3. Princípios de design (não violar)

1. **Modelos por papel, não por nome.** O código pede _gerador_, _juiz_ ou _trabalhador_; o `.env` decide provedor e modelo (`PROVEDOR_*`, `MODELO_*`).
2. **Fornecedores atrás de interfaces**, para trocar serviços e usar dublês nos testes.
3. **Nenhum teste rápido gasta token.** Testes usam modelos falsos (`nucleo/falsos.py`); os que chamam APIs reais ficam atrás do marcador `integration`.
4. **Organização por conceito de domínio** (`nucleo/`, `grafo/`, `rag/`, ...), nunca por camada técnica (`services/`, `controllers/`).
5. **Modo demonstração:** com `MODELOS_FALSOS=true` tudo roda sem chave de API.
6. O `.env` nunca é versionado. Comandos rodam a partir da **raiz** do repositório.

## 4. Estrutura atual

```
suporte-ampere/
├── AGENTS.md                     # regras de trabalho para agentes
├── CONTEXT.md                    # este arquivo (estado e próximos passos)
├── README.md
├── docker-compose.yml            # Postgres + Qdrant (127.0.0.1)
├── .env.example
├── .github/workflows/ci.yml      # ruff + pytest em main e develop
└── backend/
    ├── pyproject.toml
    ├── ampere/
    │   ├── conhecimento/         # base fictícia: entrega.md, garantia.md, reembolso.md
    │   ├── rag/                  # chunking.py (Chunk, dividir_markdown, carregar_chunks), embeddings.py (Embedder, EmbedderFastEmbed, EmbedderFalso)
    │   ├── nucleo/               # config.py, modelos.py (fábrica), falsos.py (dublês)
    │   └── grafo/                # estado.py, nos.py, montagem.py
    └── tests/
        ├── nucleo/test_modelos.py
        ├── grafo/test_grafo_minimo.py
        └── rag/test_chunking.py, test_embeddings.py
```

Ainda **não existem**: repositório vetorial/Qdrant, busca híbrida, roteador, ferramentas, guardrails, memória, API, observabilidade, evals, frontend.

## 5. Grafo atual

```
START → gerar_resposta → END
```

O diagrama no README deve crescer a cada etapa.

## 6. Roadmap

| Etapa | Conteúdo                                                          | Status |
| ----- | ----------------------------------------------------------------- | ------ |
| 0     | Fundação: config tipada, fábrica de modelos por papel, testes, CI | ✅ (tag `etapa-0` ainda não existe localmente) |
| 1     | Grafo mínimo com LangGraph (estado e nó gerador)                  | ✅ (tag `etapa-1` ainda não existe localmente) |
| 2     | RAG: chunking, embeddings, Qdrant, busca híbrida                  | 🚧 base de conhecimento, chunking e embedder prontos; falta Qdrant, busca híbrida e nó de recuperação |
| 3     | Roteador de intenção                                              | ⬜ |
| 4     | Agente com Ações (tool calling)                                   | ⬜ |
| 5     | Humano no circuito (aprovação de reembolsos)                      | ⬜ |
| 6     | Guardrails de entrada e saída                                     | ⬜ |
| 7     | Memória de curto e longo prazo                                    | ⬜ |
| 8     | API assíncrona: FastAPI, fila no Postgres, SSE                    | ⬜ |
| 9     | Observabilidade com Langfuse                                      | ⬜ |
| 10    | Evals: Recall@5, MRR, juiz calibrado                              | ⬜ |
| 11    | Frontend                                                          | ⬜ |

Cada etapa fecha com uma tag git (`etapa-N`).

## 7. Etapa em andamento: 2 — RAG

**Feito:**
- Base de conhecimento fictícia em `backend/ampere/conhecimento/` (commit `c5617da`).
- Chunking markdown (equivale ao `CHUNKER=markdown` do original): um chunk por seção `##`, com o título `#` do documento no texto. 11 chunks na base atual; `id` no formato `arquivo.md#Seção`. Código em `rag/chunking.py`, testes em `tests/rag/` (commits `2ebcbe4`, `64e7005`).
- Interface `Embedder` (`dimensao`, `embutir_documentos`, `embutir_consulta`) em `rag/embeddings.py`, com `EmbedderFastEmbed` (local, ONNX na CPU, sem token; import preguiçoso) e `EmbedderFalso` (sacola de palavras com hash, determinístico). A config já tem `MODELO_EMBEDDING` e `DIMENSAO_EMBEDDING` (padrão multilíngue de 384 dimensões), mas nada ainda lê esses valores para criar o embedder: essa ligação entra com o nó de recuperação. Dependências `fastembed` e `qdrant-client` adicionadas (commits `fc0420c`, `cabef5b`, `d4e8440`).

**Próximos passos (ordem sugerida):**
1. Interface do repositório vetorial em `rag/` (indexar chunks, buscar por consulta), com implementação Qdrant e dublê em memória.
2. Indexação no Qdrant com vetores densos + esparsos (para busca híbrida).
3. Busca híbrida (densa + lexical) com fusão de resultados (RRF).
4. Nó de recuperação no grafo: `recuperar_contexto → gerar_resposta`.
5. Testes rápidos com dublês + testes `integration` para Qdrant/embeddings reais.
6. Repetir a pergunta de referência do experimento "antes e depois do RAG" (ver `AGENTS.md`).
7. Atualizar README (tabela, diagrama, estrutura, chave Gemini) e este arquivo; fechar com tag `etapa-2`.

## 8. Convenções

- **Commits:** Conventional Commits em português (`feat`, `fix`, `test`, `docs`, `build`, `ci`, `chore`, `refactor`, `style`), escopos como `nucleo`, `grafo`, `rag`, `infra`. Ex.: `feat(rag): adiciona chunking por seção`.
- **Branches:** trabalho em `develop`; `main` estável. CI roda em ambas.
- **Comandos:**
  ```bash
  uv sync --project backend
  uv run --project backend pytest backend/tests                 # rápidos
  uv run --project backend pytest backend/tests -m integration -rs
  uv run --project backend ruff check backend
  uv run --project backend ruff format backend
  docker compose up -d
  ```
- Antes de concluir qualquer tarefa: `ruff check`, `ruff format` e testes rápidos devem passar.

## 9. Pendências conhecidas

- Definir a **licença** do repositório e conferir a do projeto original antes de tornar público.
- README e `.env.example` não mencionam o provedor Gemini nem a chave `GOOGLE_API_KEY` (nome usado em `config.py`).
- `.env.example` diz "só o que a etapa 0 usa": ampliar conforme as etapas avançam.
- Nenhuma tag `etapa-N` existe localmente: criar `etapa-0` e `etapa-1` nos commits corretos (ver `git log`) e dar push.
- O `AGENTS.md` cita `nucleo/mensagens.py` (extração de texto de mensagens Gemini), que ainda não existe: criar quando necessário.

## 10. Regras de manutenção deste arquivo

- Atualize **status do roadmap**, **estrutura**, **grafo atual** e **próximos passos** sempre que uma tarefa os alterar.
- Ao fechar uma etapa: marcar ✅, mover os próximos passos da etapa seguinte para a seção 7 e atualizar a data no topo.
- Registre decisões novas de arquitetura (e divergências em relação ao projeto original) na seção abaixo.
- **Antes de abrir ou atualizar um PR, atualize este arquivo** (estado, estrutura, próximos passos) e inclua a mudança no PR.
- Mantenha o arquivo curto e factual; detalhes longos ficam no README ou em docs próprios.

## 11. Registro de decisões

| Data       | Decisão |
| ---------- | ------- |
| 2026-12-01 | Adicionado provedor Gemini à fábrica de modelos (divergência do original, que usa OpenAI/Groq). |
| 2026-12-01 | Criado `CONTEXT.md` como contexto principal para agentes. |
| 2026-12-01 | Chunking por seção `##` com título do documento em cada chunk (igual ao `CHUNKER=markdown` do original). |
| 2026-12-01 | Criado `AGENTS.md` com regras de trabalho; status e próximos passos ficam só no `CONTEXT.md`. |
| 2026-12-03 | Embeddings locais com fastembed atrás da interface `Embedder`, separados da fábrica de modelos por papel (embedder não é LLM). |
