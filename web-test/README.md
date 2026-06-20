# web-test

Aplicacao web simples (Python + Flask) para fazer **upload de arquivos de
texto** e armazena-los em uma **base local**.

Os arquivos enviados sao gravados no diretorio `storage/` e os metadados
(nome original, nome no disco, tamanho e data de envio) ficam em um banco
SQLite local (`storage/web-test.db`).

## Recursos

- Upload de arquivos de texto (`.txt`, `.md`, `.csv`, `.log`, `.json`, `.text`)
- Listagem dos arquivos armazenados
- Download dos arquivos com o nome original
- Remocao de arquivos
- Limite de 5 MB por arquivo

## Como executar

```bash
cd web-test
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Acesse http://127.0.0.1:5000 no navegador.

## Estrutura

```
web-test/
├── app.py              # Servidor Flask e rotas
├── requirements.txt    # Dependencias Python
├── templates/
│   └── index.html      # Interface web
├── static/
│   └── style.css       # Estilos
└── storage/            # Base local (criada em runtime; ignorada pelo git)
    ├── web-test.db     # Metadados (SQLite)
    └── <arquivos>      # Arquivos enviados
```
