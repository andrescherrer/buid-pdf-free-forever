# Juntar PDFs offline

Solucao simples para unir arquivos PDF localmente, sem enviar dados para internet.

## Requisitos

- Python 3.8+

## Instalacao

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso via terminal (CLI)

```bash
python3 merge_pdfs.py arquivo1.pdf arquivo2.pdf arquivo3.pdf -o saida/unificado.pdf
```

A ordem dos arquivos na linha de comando eh a ordem final no PDF gerado.

## Uso com interface grafica (arrastar e soltar)

```bash
python3 merge_pdfs_gui.py
```

Na interface voce pode:
- arrastar e soltar arquivos PDF na lista;
- adicionar PDFs pelo botao;
- remover, limpar e reordenar (subir/descer);
- salvar o PDF unificado.

Se o arrastar/soltar nao funcionar, verifique se a dependencia `tkinterdnd2` foi instalada.

## Uso no navegador (web local)

Interface local em `http://127.0.0.1:8181` para:
- adicionar varios PDFs;
- reordenar por drag-and-drop;
- mover para cima/baixo por botao;
- visualizar nome e previa do arquivo selecionado;
- navegar pagina a pagina na previa;
- informar o nome do arquivo final antes de gerar (com sugestao automatica no formato `unificado-AAAA-MM-DD.pdf`);
- juntar e baixar o PDF final.

Observacao: o TailwindCSS eh servido localmente via `static/tailwind.css` (sem CDN).

### Atualizar CSS do Tailwind (quando alterar a interface)

```bash
npm install
npm run build:css
```

### Rodando localmente

```bash
python3 web_app.py
```

## Docker (CLI offline)

O container foi pensado para o modo CLI. A interface desktop nao e recomendada dentro do Docker.

### Build da imagem

```bash
docker build -t build-pdf .
```

### Uso com arquivos locais

Monte uma pasta local com seus PDFs no container:

```bash
docker run --rm \
  -v "$(pwd)/docs:/data" \
  build-pdf \
  /data/arquivo1.pdf /data/arquivo2.pdf /data/arquivo3.pdf \
  -o /data/unificado.pdf
```

Nesse exemplo, o arquivo final sera salvo em `./docs/unificado.pdf`.

### Rodar a interface web via Docker

```bash
docker run --rm -p 8181:8181 \
  --entrypoint python \
  -e HOST=0.0.0.0 \
  build-pdf /app/web_app.py
```

Depois, abra `http://127.0.0.1:8181` no navegador.

## Docker Compose (recomendado para uso recorrente)

### Subir a aplicacao

```bash
docker compose up --build -d
```

Abra `http://127.0.0.1:8181` no navegador.

### Ver logs

```bash
docker compose logs -f
```

### Parar a aplicacao

```bash
docker compose down
```
