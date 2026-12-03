"""Embeddings: transformam texto em vetores para busca por significado.

O resto do sistema depende só da interface `Embedder`. Qual implementação
atende (local, falsa nos testes, um provedor pago no futuro) é decidido na
montagem, não nos nós.
"""

import hashlib
import math
import re
from typing import Protocol


class Embedder(Protocol):
    dimensao: int

    def embutir_documentos(self, textos: list[str]) -> list[list[float]]: ...

    def embutir_consulta(self, texto: str) -> list[float]: ...


class EmbedderFastEmbed:
    """Embeddings locais via fastembed (ONNX, roda na CPU, sem token)."""

    def __init__(self, modelo: str, dimensao: int):
        from fastembed import TextEmbedding  # import preguiçoso: baixa o modelo na 1ª vez

        self.dimensao = dimensao
        self._modelo = TextEmbedding(model_name=modelo)

    def embutir_documentos(self, textos: list[str]) -> list[list[float]]:
        return [vetor.tolist() for vetor in self._modelo.embed(textos)]

    def embutir_consulta(self, texto: str) -> list[float]:
        return next(iter(self._modelo.embed([texto]))).tolist()


class EmbedderFalso:
    """Dublê determinístico para testes: sacola de palavras com hash, normalizada.

    Textos que compartilham palavras ficam próximos, o que permite testar busca
    sem baixar modelo nem usar rede.
    """

    def __init__(self, dimensao: int = 64):
        self.dimensao = dimensao

    def embutir_documentos(self, textos: list[str]) -> list[list[float]]:
        return [self._vetor(texto) for texto in textos]

    def embutir_consulta(self, texto: str) -> list[float]:
        return self._vetor(texto)

    def _vetor(self, texto: str) -> list[float]:
        vetor = [0.0] * self.dimensao
        for palavra in re.findall(r"\w+", texto.lower()):
            indice = int(hashlib.md5(palavra.encode()).hexdigest(), 16) % self.dimensao
            vetor[indice] += 1.0
        norma = math.sqrt(sum(x * x for x in vetor)) or 1.0
        return [x / norma for x in vetor]
