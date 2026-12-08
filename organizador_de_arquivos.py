#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Organizador de Arquivos
=======================

Organiza os arquivos de uma pasta por tipo (extensão) e por data de
modificação (ano/mês), criando automaticamente as pastas de destino.

Estrutura criada:

    <destino>/
    ├── Documentos/
    │   └── 2025/
    │       └── 07-julho/
    │           └── relatorio.docx
    ├── Imagens/
    │   └── 2026/
    │       └── 01-janeiro/
    │           └── foto.jpg
    └── ...

Como usar
---------
1. Simulação (recomendado na primeira vez — nada é movido):

       python organizador_de_arquivos.py "C:\\Users\\Voce\\Downloads" --simular

2. Organizar de verdade (move os arquivos para a pasta "Organizados",
   criada dentro da própria pasta de origem):

       python organizador_de_arquivos.py "C:\\Users\\Voce\\Downloads"

3. Escolher outra pasta de destino:

       python organizador_de_arquivos.py ./Downloads --destino ./Arquivos

4. Copiar em vez de mover (mantém os arquivos originais):

       python organizador_de_arquivos.py ./Downloads --copiar

5. Incluir também os arquivos das subpastas:

       python organizador_de_arquivos.py ./Downloads --recursivo

Opções:
    --simular / --dry-run   Mostra o que seria feito, sem mover nada.
    --destino PASTA         Pasta onde a estrutura organizada será criada.
    --copiar                Copia os arquivos em vez de movê-los.
    --recursivo             Percorre também as subpastas da origem.
    --help / -h             Exibe a ajuda completa do programa.

Requisitos: Python 3.9 ou superior. Nenhuma biblioteca externa é necessária.

Autor: Victor Hugo Ruiz Agopian — projeto de portfólio (automação em Python).
"""

from __future__ import annotations

import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuração: categorias por extensão
# ---------------------------------------------------------------------------

CATEGORIAS: dict[str, set[str]] = {
    "Imagens": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"},
    "Documentos": {".doc", ".docx", ".odt", ".txt", ".md", ".rtf"},
    "PDFs": {".pdf"},
    "Planilhas": {".xls", ".xlsx", ".ods", ".csv"},
    "Apresentacoes": {".ppt", ".pptx", ".odp"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm"},
    "Audios": {".mp3", ".wav", ".ogg", ".flac", ".aac", ".m4a"},
    "Compactados": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Codigos": {".py", ".js", ".html", ".css", ".java", ".c", ".cpp", ".sql", ".json"},
    "Executaveis": {".exe", ".msi", ".bat", ".sh"},
}

CATEGORIA_PADRAO = "Outros"
PASTA_PADRAO = "Organizados"  # destino padrão, dentro da origem

MESES_PT = {
    1: "01-janeiro", 2: "02-fevereiro", 3: "03-marco", 4: "04-abril",
    5: "05-maio", 6: "06-junho", 7: "07-julho", 8: "08-agosto",
    9: "09-setembro", 10: "10-outubro", 11: "11-novembro", 12: "12-dezembro",
}

# Inverte o mapa acima: extensão -> categoria (busca rápida)
_EXT_PARA_CATEGORIA: dict[str, str] = {
    ext: categoria
    for categoria, extensoes in CATEGORIAS.items()
    for ext in extensoes
}


def categoria_do_arquivo(arquivo: Path) -> str:
    """Retorna a categoria de um arquivo a partir da sua extensão."""
    return _EXT_PARA_CATEGORIA.get(arquivo.suffix.lower(), CATEGORIA_PADRAO)


def pasta_destino_do_arquivo(arquivo: Path, destino_base: Path) -> Path:
    """
    Monta a pasta de destino: <destino>/<Categoria>/<Ano>/<Mes>.

    A data usada é a data de modificação do arquivo (mtime).
    """
    data_modificacao = datetime.fromtimestamp(arquivo.stat().st_mtime)
    return (
        destino_base
        / categoria_do_arquivo(arquivo)
        / str(data_modificacao.year)
        / MESES_PT[data_modificacao.month]
    )


def caminho_livre(destino: Path, reservados: set[Path] | None = None) -> Path:
    """
    Evita sobrescrever arquivos: se o destino já existir (ou já tiver sido
    reservado por outro arquivo nesta mesma execução), acrescenta um
    sufixo numerado — nome (1).ext, nome (2).ext, e assim por diante.

    O conjunto `reservados` permite que a simulação mostre os mesmos nomes
    da execução real, mesmo sem criar nenhum arquivo.
    """
    reservados = reservados if reservados is not None else set()

    def ocupado(caminho: Path) -> bool:
        return caminho.exists() or caminho in reservados

    if not ocupado(destino):
        return destino

    contador = 1
    while True:
        candidato = destino.with_name(
            f"{destino.stem} ({contador}){destino.suffix}"
        )
        if not ocupado(candidato):
            return candidato
        contador += 1


def listar_arquivos(
    origem: Path, destino_base: Path, recursivo: bool
) -> tuple[list[Path], int]:
    """
    Lista os arquivos a organizar e devolve (arquivos, quantidade_ignorada).

    São ignorados:
    - pastas (apenas arquivos entram na organização);
    - a pasta de destino e a pasta padrão "Organizados" da origem, para não
      reorganizar o que já foi organizado (mesmo usando --destino);
    - o próprio script, para ele nunca se mover sozinho.
    """
    padrao = "**/*" if recursivo else "*"
    pastas_ignoradas = [destino_base.resolve(), (origem / PASTA_PADRAO).resolve()]
    script = Path(__file__).resolve()
    arquivos: list[Path] = []
    ignorados = 0
    for item in sorted(origem.glob(padrao)):
        if not item.is_file():
            continue
        caminho = item.resolve()
        if caminho == script or any(
            caminho.is_relative_to(pasta) for pasta in pastas_ignoradas
        ):
            ignorados += 1
            continue
        arquivos.append(item)
    return arquivos, ignorados


def _caminho_amigavel(caminho: Path, destino_base: Path) -> Path:
    """Mostra o caminho a partir do nome da pasta de destino (ex.: Organizados/PDFs/...)."""
    try:
        return caminho.relative_to(destino_base.parent)
    except ValueError:
        return caminho


def organizar(
    origem: Path,
    destino_base: Path,
    *,
    simular: bool = False,
    copiar: bool = False,
    recursivo: bool = False,
) -> tuple[int, int, list[str]]:
    """
    Organiza os arquivos e devolve (organizados, ignorados, erros).

    Em modo de simulação (dry-run), apenas imprime o plano: nenhuma
    pasta é criada e nenhum arquivo é movido ou copiado.
    """
    arquivos, ignorados = listar_arquivos(origem, destino_base, recursivo)
    acao = "COPIAR" if copiar else "MOVER"

    if simular:
        print("[SIMULAÇÃO] Nenhum arquivo será alterado.\n")

    organizados = 0
    erros: list[str] = []
    reservados: set[Path] = set()

    for arquivo in arquivos:
        try:
            pasta = pasta_destino_do_arquivo(arquivo, destino_base)
            destino_final = caminho_livre(pasta / arquivo.name, reservados)
            reservados.add(destino_final)

            print(f"[{acao}] {arquivo.name} -> {_caminho_amigavel(destino_final, destino_base)}")

            if not simular:
                pasta.mkdir(parents=True, exist_ok=True)
                if copiar:
                    shutil.copy2(arquivo, destino_final)
                else:
                    shutil.move(str(arquivo), str(destino_final))

            organizados += 1

        except PermissionError:
            mensagem = f"Sem permissão para acessar: {arquivo}"
            erros.append(mensagem)
            print(f"[ERRO] {mensagem}")
        except OSError as exc:
            mensagem = f"Falha ao organizar {arquivo.name}: {exc}"
            erros.append(mensagem)
            print(f"[ERRO] {mensagem}")

    return organizados, ignorados, erros


def criar_argumentos() -> argparse.ArgumentParser:
    """Define os argumentos de linha de comando do programa."""
    parser = argparse.ArgumentParser(
        description=(
            "Organiza arquivos de uma pasta por tipo (extensão) e por "
            "data de modificação (ano/mês)."
        ),
        epilog="Exemplo: python organizador_de_arquivos.py ./Downloads --simular",
    )
    parser.add_argument(
        "origem",
        help="Pasta com os arquivos que serão organizados.",
    )
    parser.add_argument(
        "--destino",
        default=None,
        help='Pasta de destino (padrão: subpasta "Organizados" dentro da origem).',
    )
    parser.add_argument(
        "--simular", "--dry-run",
        dest="simular",
        action="store_true",
        help="Simulação: mostra o que seria feito, sem mover nenhum arquivo.",
    )
    parser.add_argument(
        "--copiar",
        action="store_true",
        help="Copia os arquivos em vez de movê-los (mantém os originais).",
    )
    parser.add_argument(
        "--recursivo",
        action="store_true",
        help="Inclui também os arquivos das subpastas da origem.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Ponto de entrada: valida as pastas, organiza e imprime o resumo."""
    args = criar_argumentos().parse_args(argv)

    origem = Path(args.origem).expanduser()
    destino_base = (
        Path(args.destino).expanduser()
        if args.destino
        else origem / PASTA_PADRAO
    )

    # --- Validações iniciais -------------------------------------------------
    if not origem.exists():
        print(f"Erro: a pasta de origem não existe: {origem}", file=sys.stderr)
        return 1
    if not origem.is_dir():
        print(f"Erro: o caminho informado não é uma pasta: {origem}", file=sys.stderr)
        return 1
    if destino_base.resolve() == origem.resolve():
        print(
            "Erro: o destino não pode ser a própria pasta de origem.",
            file=sys.stderr,
        )
        return 1

    print(f"Origem : {origem.resolve()}")
    print(f"Destino: {destino_base.resolve()}")
    print(f"Modo : {'cópia' if args.copiar else 'mover'}"
          f"{' (simulação)' if args.simular else ''}\n")

    # --- Execução ------------------------------------------------------------
    try:
        organizados, ignorados, erros = organizar(
            origem,
            destino_base,
            simular=args.simular,
            copiar=args.copiar,
            recursivo=args.recursivo,
        )
    except KeyboardInterrupt:
        print("\nOperação interrompida pelo usuário.")
        return 130

    # --- Resumo final ----------------------------------------------------------
    print("\n" + "=" * 60)
    if organizados == 0 and not erros:
        print("Nenhum arquivo encontrado para organizar.")
    elif args.simular:
        print(f"Simulação concluída: {organizados} arquivo(s) seriam organizados.")
    else:
        print(f"Concluído: {organizados} arquivo(s) organizados.")

    if ignorados:
        print(f"Ignorados: {ignorados} arquivo(s) (já organizados ou o próprio script).")

    if erros:
        print(f"Atenção: {len(erros)} erro(s) durante a organização:")
        for erro in erros:
            print(f"  - {erro}")
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
