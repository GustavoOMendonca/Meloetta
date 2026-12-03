#  Project-Meloetta
---
<p align="center">
  <img src="https://github.com/GustavoOMendonca/Meloetta/blob/main/media/meloetta-pokemon%20(2).gif" width="750"/>
</p>

---
> Um player de música leve, prático e open-source construído em Python.

O **Meloetta** é um reprodutor de áudio projetado para buscar, reproduzir e organizar suas músicas favoritas diretamente pelo terminal ou interface gráfica, utilizando a potência do `yt-dlp` para a extração de streams de áudio sem a necessidade de downloads manuais.

---

##  Funções e Lógicas a Implementar (Roadmap do Código)

Esta lista detalha as funções e componentes essenciais a serem programados até a conclusão do **MVP Funcional**.

###  1. Módulo de Extração de Áudio (`audio/extractor.py`)
- [ ] `buscar_por_nome(query, max_resultados=5)`: Função que recebe o nome digitado, chama a busca `ytsearch:` do `yt-dlp` e retorna uma lista de dicionários com metadados (título, artista, duração e URL).
- [ ] `obter_url_stream(video_url)`: Função que extrai o link direto do fluxo de áudio na memória, sem realizar o download do arquivo no disco.
- [ ] `formatar_duracao(segundos)`: Função utilitária para converter a duração de segundos para o formato `MM:SS`.

###  2. Módulo Reprodutor de Som (`audio/player.py`)
- [ ] `inicializar_player()`: Função que configura e inicializa o motor de áudio (ex: `pygame.mixer.init()`).
- [ ] `tocar(stream_url)`: Função para carregar a URL da stream e iniciar a reprodução da faixa.
- [ ] `pausar()` / `retomar()`: Funções de controle do estado de reprodução.
- [ ] `parar()`: Função que interrompe a execução do áudio e limpa o buffer.
- [ ] `definir_volume(nivel)`: Função que ajusta o volume (de 0 a 100%).
- [ ] `esta_tocando()`: Função que retorna um valor booleano (`True`/`False`) informando se há áudio sendo executado.

###  3. Interface de Linha de Comando (`ui/cli.py`)
- [ ] `exibir_menu_principal()`: Imprime as opções da aplicação no terminal (1- Buscar, 2- Histórico, 3- Playlists, 0- Sair).
- [ ] `exibir_resultados_busca(resultados)`: Formata e lista os resultados da pesquisa para o usuário escolher qual música tocar.
- [ ] `loop_controle_reproducao()`: Captura teclas/comandos no terminal enquanto a música toca para pausar, alterar volume ou avançar.

###  4. Módulo de Persistência & CRUD (`database/models.py`)
- [ ] `criar_tabelas()`: Executa os comandos SQL para criar as tabelas de `historico`, `favoritos` e `playlists`.
- [ ] `salvar_no_historico(titulo, artista, url)`: Função que registra cada música tocada com data e hora.
- [ ] `adicionar_favorito(titulo, artista, url)` / `listar_favoritos()`: Funções de CRUD para gerenciar músicas curtidas.
- [ ] `criar_playlist(nome)` / `adicionar_a_playlist(playlist_id, musica_id)`: Funções para organizar faixas personalizadas.

###  5. Entrypoint da Aplicação (`main.py`)
- [ ] `main()`: Função principal que conecta o banco de dados, inicializa o áudio e roda o loop do menu do terminal.

---

##  Estrutura do Projeto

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

No Windows, instale o FFmpeg pelo WinGet:

```powershell
winget install --id Gyan.FFmpeg.Shared --exact
```

Depois, feche e reabra o terminal/VS Code e confirme que `ffmpeg -version` e
`ffprobe -version` funcionam antes de iniciar o player.

OBS : Futuramente os pré requisitos devem ser menores

---

##  Instalação e Execução 

1. **Clone o repositório:**
   ```bash
   git clone [https://github.com/GustavoOMendonca/Meloetta](https://github.com/GustavoOMendonca/Meloetta)
   cd meloetta
   ...
   ```
