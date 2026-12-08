# Organizador de Arquivos

Script em Python puro que organiza os arquivos de uma pasta por tipo e por data — projeto de automação do portfólio de Victor Hugo Ruiz Agopian.

## O que é

O script organiza os arquivos de uma pasta por **tipo (extensão)** e por **data de modificação (ano/mês)**, criando automaticamente a estrutura:

```
<destino>/
  Imagens/
    2025/
      12-dezembro/
        foto.jpg
  Documentos/
    2025/
      07-julho/
        relatorio.docx
  ...
```

As categorias são Imagens, Documentos, PDFs, Planilhas, Apresentações, Vídeos, Áudios, Compactados, Códigos, Executáveis e Outros (para extensões sem categoria).

O script **protege contra sobrescrita**: se já existir um arquivo com o mesmo nome no destino, ele acrescenta um sufixo numerado — `nome (1).ext`, `nome (2).ext` etc. Também **ignora a pasta de destino e a si mesmo** (o próprio script nunca é movido), e não reorganiza o que já foi organizado.

## Requisitos

- **Python 3.9+** — nenhuma biblioteca externa é necessária (só a biblioteca padrão).

## Uso

```bash
# Simulação (recomendado na primeira vez — mostra o plano sem mover nada)
python organizador_de_arquivos.py ./Downloads --simular

# Organizar de verdade (move os arquivos para a subpasta "Organizados")
python organizador_de_arquivos.py ./Downloads

# Escolher outra pasta de destino
python organizador_de_arquivos.py ./Downloads --destino ./Arquivos

# Copiar em vez de mover (mantém os originais)
python organizador_de_arquivos.py ./Downloads --copiar

# Incluir também os arquivos das subpastas da origem
python organizador_de_arquivos.py ./Downloads --recursivo

# Ajuda completa
python organizador_de_arquivos.py --help
```

### Opções

| Opção | Descrição |
|---|---|
| `--simular`, `--dry-run` | Mostra o que seria feito, sem mover nenhum arquivo. |
| `--destino PASTA` | Pasta de destino (padrão: subpasta `Organizados` dentro da origem). |
| `--copiar` | Copia os arquivos em vez de movê-los (mantém os originais). |
| `--recursivo` | Inclui também os arquivos das subpastas da origem. |
| `--help`, `-h` | Exibe a ajuda completa do programa. |

## Demo interativa

O arquivo `index.html` nesta mesma pasta é uma demonstração interativa do script: simula uma pasta **Downloads** com **16 arquivos de exemplo** e mostra o resultado da organização com um log estilo terminal — sem mexer em nada no seu computador.

O botão **"Baixar o script real (.py)"** do demo baixa este arquivo `organizador_de_arquivos.py` — o script de verdade, o mesmo que está nesta pasta.
