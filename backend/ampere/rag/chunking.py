"""Chunking por seção de documentos Markdown.

Equivale ao CHUNKER=markdown do projeto original (anwarhermuche/suporte-ampere):
cada seção `##` vira um chunk, e o título `#` do documento é repetido em todos
eles para que um chunk isolado não perca o contexto de qual política ele fala.
"""

import re
from dataclasses import dataclass
from pathlib import Path

PASTA_CONHECIMENTO = Path(__file__).resolve().parent.parent / "conhecimento"

_TITULO = re.compile(r"^# (.+)$", re.MULTILINE)
_SECAO = re.compile(r"^## (.+)$", re.MULTILINE)


@dataclass(frozen=True)
class Chunk:
    fonte: str  # nome do arquivo de origem, ex.: "reembolso.md"
    titulo: str  # título do documento, ex.: "Política de Reembolso"
    secao: str  # título da seção, ex.: "Arrependimento"
    texto: str  # o que será embutido: título + seção + corpo

    @property
    def id(self) -> str:
        return f"{self.fonte}#{self.secao}"


def dividir_markdown(conteudo: str, fonte: str) -> list[Chunk]:
    """Corta um documento Markdown em um chunk por seção `##`."""
    achado = _TITULO.search(conteudo)
    if achado is None:
        raise ValueError(f"{fonte}: documento sem título '# '")
    titulo = achado.group(1).strip()

    cabecalhos = list(_SECAO.finditer(conteudo))
    chunks = []
    for i, cabecalho in enumerate(cabecalhos):
        fim = cabecalhos[i + 1].start() if i + 1 < len(cabecalhos) else len(conteudo)
        secao = cabecalho.group(1).strip()
        corpo = conteudo[cabecalho.end() : fim].strip()
        chunks.append(
            Chunk(
                fonte=fonte,
                titulo=titulo,
                secao=secao,
                texto=f"# {titulo}\n\n## {secao}\n\n{corpo}",
            )
        )
    return chunks


def carregar_chunks(pasta: Path = PASTA_CONHECIMENTO) -> list[Chunk]:
    """Lê todos os `.md` da pasta (em ordem alfabética) e devolve seus chunks."""
    chunks = []
    for arquivo in sorted(pasta.glob("*.md")):
        chunks.extend(dividir_markdown(arquivo.read_text(encoding="utf-8"), arquivo.name))
    return chunks
