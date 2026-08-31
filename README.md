#  Meloetta

> Um player de música leve, prático e open-source construído em Python.

O **Meloetta** é um reprodutor de áudio projetado para buscar, reproduzir e organizar suas músicas favoritas diretamente pelo terminal ou interface gráfica, utilizando a potência do `yt-dlp` para a extração de streams de áudio sem a necessidade de downloads manuais.

---

## Funcionalidades

- [ ] Busca e reprodução direta por nome da música ou link.
- [ ] Gerenciamento de filas de reprodução (Queue).
- [ ] Criação de playlists e histórico de reprodução via SQLite.
- [ ] Interface gráfica (GUI) simples e intuitiva.

---

## 📂 Estrutura do Projeto

O **Meloetta** é estruturado de forma modular para garantir manutenibilidade, separação de responsabilidades e escalabilidade.

```text
meloetta/
│
├── meloetta/                 # Pacote principal da aplicação
│   ├── __init__.py           # Inicializador do pacote Python
│   ├── config.py             # Configurações globais (caminhos, parâmetros)
│   │
│   ├── audio/                # Módulo de busca e reprodução de áudio
│   │   ├── __init__.py
│   │   ├── extractor.py      # Integração com yt-dlp (busca e extração de stream)
│   │   └── player.py         # Controle de áudio (play, pause, stop, volume)
│   │
│   ├── database/             # Módulo de persistência de dados
│   │   ├── __init__.py
│   │   ├── connection.py     # Inicialização e conexões do SQLite
│   │   └── models.py         # Operações CRUD (playlists, favoritos, histórico)
│   │
│   └── ui/                   # Módulo de interfaces de usuário
│       ├── __init__.py
│       ├── cli.py            # Interface de linha de comando
│       └── app_gui.py        # Interface gráfica (CustomTkinter)
│
├── .gitignore                # Arquivos e pastas ignorados pelo Git
├── LICENSE                   # Licença GNU General Public License v3.0 (GPLv3)
├── README.md                 # Documentação principal do repositório
├── requirements.txt          # Dependências do projeto
└── main.py                   # Ponto de entrada (Entrypoint) da aplicação
```
---

##  Pré-requisitos

Antes de iniciar, você precisará ter instalado em sua máquina:

- [Python 3.10+](https://www.python.org/)
- [Git](https://git-scm.com/)
- **FFmpeg** (necessário para o processamento do áudio)

OBS : Futuramente os pré requisitos devem ser menores

---

##  Instalação e Execução 

1. **Clone o repositório:**
   ```bash
   git clone [https://github.com/GustavoOMendonca/Meloetta](https://github.com/GustavoOMendonca/Meloetta)
   cd meloetta
   ...
   ```