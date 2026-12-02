# MELLOETA — Especificação de Design TUI & Diretrizes para GitHub Copilot

> **Objetivo deste documento:** Servir como fonte única da verdade (*Single Source of Truth*) para o GitHub Copilot e desenvolvedores implementarem a interface de linha de comando (TUI - *Text User Interface*) do player de áudio local **MELLOETA** no VS Code, mantendo fidelidade estética, alinhamento monoespaçado rigoroso e arquitetura modular.

---

## 1. Direção de Arte e Referências Visuais

A identidade visual do **MELLOETA** combina a ergonomia de players clássicos de terminal com a estética moderna e refinada de editores baseados em teclado:

1. **LazyVim / Telescope (Neovim):**
   * **Dashboard de Entrada:** Logo tipográfico em blocos no topo, menu centralizado com opções limpas e atalhos de tecla única alinhados à direita (`f`, `l`, `p`, `v`, `c`, `q`).
   * **Janelas e Modais:** Contornos arredondados (`╭ ─ ╮ │ ╰ ╯`) com títulos embutidos diretamente na borda superior (ex.: `╭─ Tracks ─╮`).
   * **Statusline (estilo *lualine*):** Barra inferior compacta exibindo o modo atual (`NORMAL`, `SEARCH`, `PLAYING`), dicas de atalhos contextuais e estado do sistema (`44.1kHz │ VOL 75%`).
2. **cmus & musikcube:**
   * **Layout Split-Pane (Painéis Divididos):** Navegação hierárquica de `Artists / Albums` à esquerda (com indicadores de expansão `▸` e `▾`) e lista tabular de `Tracks` à direita (com índice, título, duração e codec/bitrate).
   * **Foco em Teclado:** Navegação vim-like (`j`/`k` ou setas), seleção instantânea e rodapé de controle contínuo.
3. **Spectrum (CLI Music Player):**
   * **Painel de Metadados Técnicos (`Audio Info`):** Exibição clara de `Codec`, `Sample Rate`, `Bitrate` e `Output`.
   * **Visualizador Integrado:** Alternância por abas no painel inferior direito (`1:spectrum 2:eq 3:lyrics`) usando blocos de altura variável (`▁ ▂ ▃ ▄ ▅ ▆ ▇ █`).

---

## 2. Regras Técnicas Obrigatórias (Para o Copilot Seguir)

Ao gerar código de renderização, componentes de UI ou strings ASCII/Unicode, **o Copilot DEVE obedecer estritamente às seguintes regras**:

1. **Grid Monoespaçado e Largura Dinâmica Segura:**
   * Nunca utilize emojis coloridos padrão (ex.: 🎵, 🎧), pois possuem largura dupla inconsistente entre emuladores de terminal e quebram o alinhamento vertical das bordas.
   * Utilize **apenas** caracteres box-drawing Unicode (`╭ ╮ ╰ ╯ ─ │ ├ ┤`), blocos geométricos (`█ ▀ ▄ ░ ▒ ▁ ▂ ▃ ▄ ▅ ▆ ▇`), símbolos geométricos simples (`▸ ▾ ▶ ❚❚ ◄◄ ►► ● ━`) e glifos Nerd Font de largura simples (`1 célula`) quando habilitado.
   * Todos os painéis devem calcular a largura (`width`) dinamicamente com base no tamanho do terminal (`columns`), truncando strings longas com reticências (`…`) antes de atingir a borda direita (`│`).
2. **Paleta de Cores Semântica (Tema Synthwave / Tokyo Night / Catppuccin):**
   * **Borda Inativa:** Cinza ardósia / azul acinzentado (`#565f89`).
   * **Borda Ativa (Painel em Foco):** Ciano elétrico ou Roxo neon (`#7aa2f7` / `#bb9af7`).
   * **Item Selecionado / Tocando Agora:** Destaque em Âmbar/Dourado (`#e0af68`) ou Verde Menta (`#9ece6a`) com indicador `▶`.
   * **Visualizador de Espectro:** Gradiente vertical (base em azul/roxo, picos em ciano/magenta).
3. **Arquitetura de Componentes TUI:**
   * Separe a **lógica de áudio** (reprodução, leitura de metadados, fila) da **camada de apresentação (TUI)**.
   * Utilize uma biblioteca TUI robusta compatível com a linguagem do projeto (ex.: **Textual** ou **Rich** em Python; **Ratatui** em Rust; **Bubble Tea + Lipgloss** em Go; **Ink** ou **Blessed** em TypeScript/Node.js) para gerenciar o *alternate screen buffer*, eventos de teclado e re-renderização sem flicker.

---

## 3. Especificação Visual das Telas (Blueprints ASCII/Unicode)

### 3.1. Tela 01: Dashboard Inicial (Estilo LazyVim)
Exibida ao iniciar o `melloeta` sem argumentos ou ao pressionar a tecla de atalho do menu inicial (`Home`).

```text
╭──────────────────────────────────────────────────────────────────────────────╮
│                                                                              │
│          ███╗   ███╗███████╗██╗     ██╗      ██████╗ ███████╗████████╗ █████╗│
│          ████╗ ████║██╔════╝██║     ██║     ██╔═══██╗██╔════╝╚══██╔══╝██╔══██│
│          ██╔████╔██║█████╗  ██║     ██║     ██║   ██║█████╗     ██║   ███████│
│          ██║╚██╔╝██║██╔══╝  ██║     ██║     ██║   ██║██╔══╝     ██║   ██╔══██│
│          ██║ ╚═╝ ██║███████╗███████╗███████╗╚██████╔╝███████╗   ██║   ██║  ██│
│          ╚═╝     ╚═╝╚══════╝╚══════╝╚══════╝ ╚═════╝ ╚══════╝   ╚═╝   ╚═╝  ╚═│
│                        ~ terminal audio engine // v0.1 ~                     │
│                                                                              │
│                 ╭──────────────────────────────────────────╮                 │
│                 │    Buscar Faixa / Artista           f   │                 │
│                 │  󰲸  Biblioteca Local                 l   │                 │
│                 │  󰐑  Playlists                        p   │                 │
│                 │  󰄨  Visualizador & Equalizador       v   │                 │
│                 │  󰒓  Configurações & Pastas           c   │                 │
│                 │    Sair                             q   │                 │
│                 ╰──────────────────────────────────────────╯                 │
│                                                                              │
│                       󰎈  1.420 faixas indexadas em ~/Music                   │
│                                                                              │
├──────────────────────────────────────────────────────────────────────────────┤
│  IDLE  │ 󰝚 Nenhuma faixa em execução                     │ 44.1kHz │ VOL 75% │
╰──────────────────────────────────────────────────────────────────────────────╯
```

### 3.2. Tela 02: Workspace Principal (Biblioteca + Visualizador + Player)
Tela principal de navegação e reprodução, inspirada no `musikcube` + `Spectrum` + `LazyVim`.

```text
╭─ Artists / Albums ─────────╮╭─ Tracks (~/Music/Synthwave) ───────────────────╮
│ ▸ Tous les artistes        ││   #  Title                     Time    Bitrate │
│   Daft Punk                ││   1. Veridis Quo               05:45   320kbps │
│   Kavinsky                 ││   2. Nightcall                 04:18   FLAC    │
│ ▾ Nouvelle Vague           ││ ▶ 3. Guns Of Brixton           04:08   320kbps │
│     Bande A' Part          ││   4. Love Will Tear Us Apart   03:19   320kbps │
│   ▸ Best Of (2010)         ││   5. Blue Monday               03:05   FLAC    │
│     Couleurs sur Paris     ││   6. Resonance                 03:32   FLAC    │
│   Pink Floyd               ││   7. Sunset                    04:21   320kbps │
│   The Prodigy              ││                                                │
├─ Audio Info ───────────────┤├─ Visualizer (1:spectrum 2:eq 3:lyrics) ────────┤
│ Codec   : FLAC 24-bit      ││   ▁ ▄ █ ▆ ▃ ▇ █ ▅ ▂ ▆ █ ▄ ▂ ▅ ▇ ▃ ▁ ▄ ▆ ▃ ▁    │
│ Rate    : 44.1 kHz         ││ ▁ █ █ █ █ ▆ █ █ █ ▄ █ █ ▆ ▄ █ █ █ ▅ ▂ █ █ ▅ ▂  │
│ Output  : PulseAudio       ││ █ █ █ █ █ █ █ █ █ █ █ █ █ █ █ █ █ █ █ █ █ █ █  │
╰────────────────────────────╯╰────────────────────────────────────────────────╯
╭─ Player ─────────────────────────────────────────────────────────────────────╮
│  󰎈  Nouvelle Vague - Guns Of Brixton (Best Of)             [shuffle] [repeat]│
│  ◄◄  ▶/❚❚  ►►   ━━━━━━━━━━━━━━●──────────────────────────   02:39 / 04:08    │
╰──────────────────────────────────────────────────────────────────────────────╯
 NORMAL │ b browse │ f filter │ t tracks │ v visualizer │ s settings │ q quit  
```

### 3.3. Tela 03: Modal Flutuante de Busca (Estilo Telescope)
Sobreposto ao centro da tela quando o usuário pressiona `f` ou `/`.

```text
╭─ Fuzzy Search (~/Music) ─────────────────────────────────────────── 14/1420 ─╮
│ ❯ guns of brixton█                                                           │
├──────────────────────────────────────────────────────────────────────────────┤
│ ▶ Nouvelle Vague - Guns Of Brixton (Best Of)                         [04:08] │
│   The Clash - The Guns of Brixton (London Calling)                   [03:07] │
│   Nouvelle Vague - Guns Of Brixton (Live au Caprices Festival)       [04:32] │
│                                                                              │
│                                                                              │
╰─ [Enter] Tocar Agora ── [Ctrl+A] Add à Fila ── [Esc] Fechar ─────────────────╯
```

---

## 4. Especificação de Animações em Terminal

Para manter o consumo de CPU baixo e a fluidez visual, o Copilot deve implementar animações baseadas em **ciclos de tick (FPS controlado entre 15 e 30 FPS)** apenas nos componentes ativos:

1. **Espectro de Áudio (`Visualizer`):**
   * Array de barras utilizando os 8 níveis de blocos verticais: `[" ", "▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"]`.
   * Enquanto a música estiver em `PLAYING`, atualizar as alturas com suavização (*decay*) entre frames; quando em `PAUSED`, reduzir gradualmente as barras até `▁`.
2. **Barra de Progresso (`Player`):**
   * Renderizar com linha preenchida (`━`), cursor circular (`●`) e trilha restante (`─`), recalculando proporcionalmente à largura atual da janela.
3. **Indicador de Faixa Ativa:**
   * Alternar sutilmente o ícone ou cor do marcador `▶` / `󰎈` na lista de reprodução.

---

## 5. Mapeamento de Atalhos (Keybindings Padrão)

| Tecla | Contexto | Ação |
| :--- | :--- | :--- |
| `j` / `↓` e `k` / `↑` | Listas | Navegar para baixo / cima |
| `h` / `←` e `l` / `→` | Workspace | Alternar foco entre painel de Artistas e Faixas |
| `Enter` | Listas / Busca | Expandir álbum ou iniciar reprodução da faixa selecionada |
| `Space` | Global | Play / Pause |
| `n` / `p` | Global | Próxima faixa / Faixa anterior |
| `f` ou `/` | Global | Abrir modal flutuante de busca (Telescope style) |
| `1`, `2`, `3` | Painel Direito | Alternar aba do visualizador (`Spectrum`, `Equalizer`, `Lyrics`) |
| `+` / `-` | Global | Aumentar / Diminuir volume em 5% |
| `s` / `r` | Global | Alternar Shuffle / Repeat |
| `Esc` | Modais | Fechar modal ou voltar ao Dashboard |
| `q` | Global | Encerrar aplicação restaurando o terminal |

---

## 6. Guia de Execução: Como Instruir o GitHub Copilot no VS Code

Para que o Copilot aplique este documento de forma precisa e consistente no seu projeto, siga este fluxo de trabalho dentro do VS Code:

### Passo 1: Salvar como Contexto Permanente do Projeto
1. Salve este arquivo na raiz do seu repositório como `UI_DESIGN_SPEC.md` (ou dentro de `.github/copilot-instructions.md` se quiser que o Copilot leia as regras automaticamente em todos os prompts).
2. Caso utilize `.github/copilot-instructions.md`, adicione a seguinte linha no topo dele:
   ```markdown
   Siga rigorosamente a especificação de layout, caracteres box-drawing, atalhos e estilo TUI definidos em `UI_DESIGN_SPEC.md`.
   ```

### Passo 2: Usar o Copilot Chat (Modo *Agent* ou *Edit*) com Referência Explícita
Abra o **Copilot Chat** (`Ctrl + Shift + I` ou `Cmd + Shift + I`), selecione o modo **Agent** (para criar múltiplos arquivos) e mencione este arquivo usando `#file:UI_DESIGN_SPEC.md`.

**Exemplo de Prompt para criar a estrutura inicial da TUI:**
> *"Com base no #file:UI_DESIGN_SPEC.md, crie a estrutura modular da interface TUI do MELLOETA usando [sua biblioteca TUI, ex: Textual / Bubble Tea / Ratatui / Ink]. Implemente primeiro o componente `DashboardView` (Seção 3.1) e o `StatusLine` inferior, garantindo bordas arredondadas `╭─╮`, responsividade à largura do terminal e navegação por teclas de atalho."*

**Exemplo de Prompt para criar a tela principal (Split-Pane):**
> *"Seguindo a Seção 3.2 e as regras da Seção 2 do #file:UI_DESIGN_SPEC.md, implemente a `MainWorkspaceView` contendo os 4 painéis (`Artists / Albums`, `Tracks`, `Audio Info` e `Visualizer`) mais o painel `Player` no rodapé. Garanta que o painel em foco tenha borda destacada e que os textos longos sejam truncados com `…` sem quebrar o alinhamento."*

**Exemplo de Prompt para integrar o Visualizador Animado:**
> *"Implemente o widget `SpectrumVisualizer` descrito na Seção 4 do #file:UI_DESIGN_SPEC.md, utilizando os caracteres `▁▂▃▄▅▆▇█` com animação suave a 20 FPS enquanto o estado do player for `PLAYING` e decaimento gradual para `▁` quando pausado."*

### Passo 3: Checklist de Revisão do Código Gerado pelo Copilot
Sempre que o Copilot gerar um componente visual, verifique:
- [ ] **Nenhum emoji largo** foi inserido dentro de caixas com bordas laterais (`│ ... │`).
- [ ] **Redimensionamento de janela** não quebra as linhas (o componente usa cálculo dinâmico de largura em vez de strings fixas de 80 colunas engessadas).
- [ ] **Saída limpa:** Ao pressionar `q` ou `Ctrl+C`, o cursor do terminal é restaurado e o *alternate screen* é fechado corretamente.