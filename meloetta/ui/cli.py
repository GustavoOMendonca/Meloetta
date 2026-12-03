from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import ModalScreen, Screen
from textual.widgets import DataTable, Input, Label, Static

from meloetta.audio.extractor import AudioExtractor
from meloetta.audio.player import AudioPlayer


class Logo(Static):
    DEFAULT_CSS = """
    Logo {
        height: 9;
        content-align: center middle;
        color: #bb9af7;
        text-style: bold;
    }
    """

    def render(self):
        return (
            "███╗   ███╗███████╗██╗     ██╗      ██████╗ ███████╗████████╗ █████╗\n"
            "████╗ ████║██╔════╝██║     ██║     ██╔═══██╗██╔════╝╚══██╔══╝██╔══██║\n"
            "██╔████╔██║█████╗  ██║     ██║     ██║   ██║█████╗     ██║   ███████║\n"
            "██║╚██╔╝██║██╔══╝  ██║     ██║     ██║   ██║██╔══╝     ██║   ██╔══██║\n"
            "██║ ╚═╝ ██║███████╗███████╗███████╗╚██████╔╝███████╗   ██║   ██║  ██║\n"
            "╚═╝     ╚═╝╚══════╝╚══════╝╚══════╝ ╚═════╝ ╚══════╝   ╚═╝   ╚═╝  ╚═╝"
        )


class MenuItem(Label):
    pass


class SearchModal(ModalScreen):
    DEFAULT_CSS = """
    SearchModal {
        align: center middle;
        background: #1a1b2699;
    }
    #search-card {
        width: 90%;
        max-width: 86;
        height: 16;
        border: round #7aa2f7;
        background: #1a1b26;
        padding: 1 2;
    }
    #search-input {
        width: 100%;
        margin-bottom: 1;
        border: tall #565f89;
    }
    #search-results {
        height: 8;
        background: #1a1b26;
    }
    #loading-message {
        height: 3;
        color: #9ece6a;
        content-align: center middle;
        text-style: bold;
    }
    """

    BINDINGS = [
        ("escape", "dismiss", "Fechar"),
    ]

    def __init__(self, extractor):
        super().__init__()
        self.extractor = extractor

    def compose(self) -> ComposeResult:
        yield Container(
            Input(placeholder="Buscar música ou artista", id="search-input"),
            DataTable(id="search-results", zebra_stripes=True, cursor_type="row"),
            id="search-card",
        )

    def on_mount(self):
        self.search_results = []
        table = self.query_one(DataTable)
        table.add_columns("#", "Faixa", "Artista", "Tempo")
        self.query_one(Input).focus()

    def on_input_submitted(self, event: Input.Submitted):
        term = event.value.strip()
        if term:
            self.loading_message = Static("Carregando…", id="loading-message")
            self.mount(self.loading_message, before="#search-results")
            self._loading_timer = self.set_interval(0.12, self._animate_loading)
            self._loading_frame = 0
            self.run_worker(
                lambda: self._search(term),
                exclusive=True,
                thread=True,
            )

    def _animate_loading(self):
        frames = (
            "  ╭──╮  Buscando…\n  │  ◉  │\n  ╰─╯╯╯",
            "  ╭──╮  Buscando…\n  │ ◉  │\n  ╰─╯╯╯",
            "  ╭──╮  Buscando…\n  │  ◉ │\n  ╰─╯╯╯",
            "  ╭──╮  Buscando…\n  │ ◉  │\n  ╰╯╯─╯",
        )
        if hasattr(self, "loading_message"):
            self.loading_message.update(frames[self._loading_frame % len(frames)])
            self._loading_frame += 1

    def _search(self, term: str):
        try:
            results = self.extractor.buscar_por_nome(term, max_resultados=10)
        except Exception as error:
            self.app.call_from_thread(
                self.app.notify,
                f"Falha na busca: {error}",
                title="YouTube",
                severity="error",
            )
            self.app.call_from_thread(self._stop_loading)
            return

        self.app.call_from_thread(self._populate_results, results)

    def _stop_loading(self):
        if hasattr(self, "_loading_timer"):
            self._loading_timer.stop()
        if hasattr(self, "loading_message"):
            self.loading_message.remove()

    def on_data_table_row_selected(self, event: DataTable.RowSelected):
        if event.data_table.id == "search-results":
            self._select_result(event.cursor_row)

    def _select_result(self, row_index: int) -> None:
        if 0 <= row_index < len(self.search_results):
            self.dismiss((list(self.search_results), row_index))

    def _populate_results(self, results):
        self._stop_loading()
        self.search_results = list(results)
        table = self.query_one(DataTable)
        table.clear()
        table.cursor_type = "row"
        for index, track in enumerate(results, start=1):
            title = track.get("titulo") or "Sem título"
            duration = self.extractor.formatar_duracao(track.get("duracao") or 0)
            table.add_row(str(index), title, "YouTube", duration, key=str(index - 1))

        if not results:
            table.add_row("—", "Nenhum resultado encontrado", "", "")
            return

        table.focus()

        workspace_screens = self.app.screen_stack
        for screen in reversed(workspace_screens):
            if isinstance(screen, WorkspaceScreen):
                screen.set_search_results(results)
                break


class WorkspaceScreen(Screen):
    DEFAULT_CSS = """
    WorkspaceScreen {
        background: #1a1b26;
    }
    #workspace-top {
        height: 1fr;
    }
    #artists {
        width: 28;
        border: round #565f89;
        padding: 0 1;
    }
    #tracks {
        width: 1fr;
        border: round #7aa2f7;
        padding: 0 1;
    }
    #lower {
        height: 10;
    }
    #audio-info {
        width: 28;
        border: round #565f89;
        padding: 0 1;
    }
    #visualizer {
        width: 1fr;
        border: round #565f89;
        padding: 0 1;
    }
    #player {
        height: 5;
        border: round #565f89;
        padding: 0 1;
    }
    #workspace-status {
        height: 1;
        background: #24283b;
        color: #c0caf5;
    }
    """

    BINDINGS = [
        Binding("escape", "dashboard", "Dashboard"),
        Binding("f", "search", "Buscar"),
        ("slash", "search", "Buscar"),
        ("j", "down", "Baixo"),
        ("k", "up", "Cima"),
        ("enter", "play_row", "Tocar"),
        ("space", "toggle_play", "Play/Pause"),
        ("n", "next_track", "Próxima"),
        ("p", "previous_track", "Anterior"),
        ("plus", "volume_up", "Volume +"),
        ("minus", "volume_down", "Volume -"),
        ("q", "quit", "Sair"),
    ]

    def __init__(
        self,
        search_results: list[dict] | None = None,
        selected_index: int = 0,
    ) -> None:
        super().__init__()
        self.search_results = list(search_results or [])
        self.selected_index = selected_index

    def compose(self) -> ComposeResult:
        yield Horizontal(
            Vertical(
                Static("Artists / Albums", classes="panel-title"),
                Static("▸ YouTube\n  Sugestões recentes\n▸ Resultados locais"),
                id="artists",
            ),
            Vertical(
                Static("Tracks (YouTube Search)", classes="panel-title"),
                DataTable(id="track-table", zebra_stripes=True, cursor_type="row"),
                id="tracks",
            ),
            id="workspace-top",
        )
        yield Horizontal(
            Vertical(
                Static("Audio Info", classes="panel-title"),
                Static("Codec   : Auto\nRate    : 44.1 kHz\nOutput  : Auto\nBitrate : --"),
                id="audio-info",
            ),
            Vertical(
                Static("Visualizer (1:spectrum 2:eq 3:lyrics)", classes="panel-title"),
                Static("▁ ▃ ▅ ▇ █ ▆ ▄ ▂ ▃ ▅ █ ▇ ▄ ▂▁", id="spectrum"),
                id="visualizer",
            ),
            id="lower",
        )
        yield Static("  Nenhuma faixa em execução   ◄◄   ▶/❚❚   ►►   00:00 / 00:00", id="player")
        yield Static("  NORMAL │ b browse │ f filter │ t tracks │ v visualizer │ q quit", id="workspace-status")

    def on_mount(self):
        table = self.query_one(DataTable)
        table.add_columns("#", "Título", "Tempo", "Fonte")
        self.set_search_results(self.search_results, self.selected_index)
        self.set_interval(0.08, self.update_player_ui)

    def action_dashboard(self):
        self.app.pop_screen()

    def action_search(self):
        self.app.action_search()

    def set_search_results(
        self,
        results: list[dict],
        selected_index: int = 0,
    ) -> None:
        self.search_results = list(results)
        self.selected_index = selected_index
        table = self.query_one("#track-table", DataTable)
        table.clear()
        for index, track in enumerate(self.search_results, start=1):
            title = track.get("titulo") or "Sem título"
            duration = self.app.extractor.formatar_duracao(track.get("duracao") or 0)
            table.add_row(
                str(index), title, duration, "YouTube",
                key=str(index - 1),
            )

    def action_down(self):
        table = self.query_one(DataTable)
        table.action_cursor_down()

    def action_up(self):
        table = self.query_one(DataTable)
        table.action_cursor_up()

    def action_play_row(self):
        table = self.query_one(DataTable)
        if table.cursor_row is None or not self.search_results:
            return
        index = table.cursor_row
        if 0 <= index < len(self.search_results):
            track = self.search_results[index]
            self.app.player.adicionar_fila(self.search_results, index)
            self.app.player.tocar_faixa(track)
            self.update_player(track)

    def action_toggle_play(self):
        self.app.player.alternar_play_pause()

    def action_next_track(self):
        if self.app.player.tocar_proxima():
            self.update_player(self.app.player.queue[self.app.player.current_index])

    def action_previous_track(self):
        if self.app.player.tocar_anterior():
            self.update_player(self.app.player.queue[self.app.player.current_index])

    def action_volume_up(self):
        self.app.player.ajustar_volume(5)

    def action_volume_down(self):
        self.app.player.ajustar_volume(-5)

    def update_player(self, track):
        title = track.get("titulo") or "Faixa sem título"
        duration = int(track.get("duracao") or 0)
        self.query_one("#player", Static).update(
            f"  MELLOETA   {title[:48]}   [shuffle] [repeat]\n"
            f"  ◄◄   ▶/❚❚   ►►   ━━━━━━━━━━●──────────   00:00 / {self.app.extractor.formatar_duracao(duration)}"
        )

    def update_player_ui(self):
        player = self.app.player
        track = player.current_track
        if not track:
            return

        elapsed = int(player.progresso_segundos())
        duration = int(track.get("duracao") or 0)
        elapsed_text = self.app.extractor.formatar_duracao(elapsed)
        duration_text = self.app.extractor.formatar_duracao(duration)
        title = track.get("titulo") or "Faixa sem título"

        if player.state == "ERROR":
            error = getattr(player, "last_error", "Erro desconhecido")
            self.query_one("#player", Static).update(
                f"  ERRO   {title[:48]}\n  {error[:96]}"
            )
            return

        if duration > 0:
            ratio = max(0.0, min(1.0, elapsed / duration))
        else:
            ratio = 0.0
        width = 30
        filled = int(width * ratio)
        progress = "━" * filled + "●" + "─" * max(0, width - filled)
        marker = "❚❚" if player.state == "PLAYING" else "▶"
        state = player.state
        player_status = "CARREGANDO" if player.state == "LOADING" else "MELLOETA"

        spectrum = "▁ ▃ ▅ ▇ █ ▆ ▄ ▂ ▃ ▅ █ ▇ ▄ ▂▁"
        if state == "PLAYING":
            blocks = "▁▂▃▄▅▆▇█"
            frame = (elapsed * 12) % len(blocks)
            spectrum = " ".join(blocks[(frame + i) % len(blocks)] for i in range(18))

        self.query_one("#spectrum", Static).update(spectrum)
        self.query_one("#player", Static).update(
            f"  {player_status}   {title[:48]}   [shuffle] [repeat]\n"
            f"  ◄◄   {marker}   ►►   {progress}   {elapsed_text} / {duration_text}"
        )


class MeloettaApp(App):
    TITLE = "MELLOETA"
    CSS = """
    Screen {
        background: #1a1b26;
    }
    #main {
        align: center middle;
        width: 100%;
        height: 100%;
    }
    #card {
        width: 76;
        height: 31;
        border: round #565f89;
        align: center middle;
    }
    #logo {
        width: 100%;
        height: 9;
        content-align: center middle;
        color: #bb9af7;
        text-style: bold;
    }
    #tagline {
        width: 100%;
        height: 1;
        content-align: center middle;
        color: #7aa2f7;
    }
    #menu {
        width: 48;
        height: 9;
        border: round #565f89;
        margin: 1 0 0 0;
    }
    MenuItem {
        width: 100%;
        height: 1;
        padding: 0 1;
        color: #c0caf5;
    }
    MenuItem.selected {
        color: #e0af68;
        text-style: bold;
        background: #24283b;
    }
    #status {
        dock: bottom;
        width: 100%;
        height: 1;
        color: #c0caf5;
        background: #24283b;
    }
    """

    BINDINGS = [
        Binding("f", "search", "Buscar"),
        Binding("l", "library", "Biblioteca"),
        Binding("p", "playlists", "Playlists"),
        Binding("v", "visualizer", "Visualizador"),
        Binding("c", "settings", "Configurações"),
        Binding("q", "quit", "Sair"),
        ("down", "next_item", "Próximo"),
        ("up", "previous_item", "Anterior"),
    ]

    def __init__(self):
        super().__init__()
        self.extractor = AudioExtractor()
        self.player = AudioPlayer()
        self.selected_index = 0
        self.menu_items = [
            ("f", "Buscar Faixa / Artista"),
            ("l", "Biblioteca Local"),
            ("p", "Playlists"),
            ("v", "Visualizador & Equalizador"),
            ("c", "Configurações & Pastas"),
            ("q", "Sair"),
        ]

    def compose(self) -> ComposeResult:
        yield Container(
            Container(
                Static(
                    "███╗   ███╗███████╗██╗     ██╗      ██████╗ ███████╗████████╗ █████╗\n"
                    "████╗ ████║██╔════╝██║     ██║     ██╔═══██╗██╔════╝╚══██╔══╝██╔══██║\n"
                    "██╔████╔██║█████╗  ██║     ██║     ██║   ██║█████╗     ██║   ███████║\n"
                    "██║╚██╔╝██║██╔══╝  ██║     ██║     ██║   ██║██╔══╝     ██║   ██╔══██║\n"
                    "██║ ╚═╝ ██║███████╗███████╗███████╗╚██████╔╝███████╗   ██║   ██║  ██║\n"
                    "╚═╝     ╚═╝╚══════╝╚══════╝╚══════╝ ╚═════╝ ╚══════╝   ╚═╝   ╚═╝  ╚═╝",
                    id="logo",
                ),
                Static("~ terminal audio engine // v0.1 ~", id="tagline"),
                Container(*[
                    MenuItem(f"  {label:<35} {key}")
                    for key, label in self.menu_items
                ], id="menu"),
                Static("  0 faixas indexadas em ~/Music", id="library-count"),
                id="card",
            ),
            id="main",
        )
        yield Static(
            "  IDLE  │ Nenhuma faixa em execução                     │ 44.1kHz │ VOL 75%  ",
            id="status",
        )

    def on_mount(self):
        self._refresh_selection()

    def _refresh_selection(self):
        items = self.query(MenuItem)
        for index, item in enumerate(items):
            item.set_class(index == self.selected_index, "selected")

    def action_next_item(self):
        self.selected_index = (self.selected_index + 1) % len(self.menu_items)
        self._refresh_selection()

    def action_previous_item(self):
        self.selected_index = (self.selected_index - 1) % len(self.menu_items)
        self._refresh_selection()

    def action_search(self):
        self.push_screen(
            SearchModal(self.extractor),
            callback=self._play_search_result,
        )

    def _play_search_result(
        self,
        selection: tuple[list[dict], int] | None,
    ) -> None:
        if selection is None:
            return

        tracks, index = selection
        if not 0 <= index < len(tracks):
            return

        track = tracks[index]
        self.player.adicionar_fila(tracks, index)
        self.player.tocar_faixa(track)

        workspace_screens = [
            screen for screen in self.screen_stack
            if isinstance(screen, WorkspaceScreen)
        ]
        if workspace_screens:
            workspace = workspace_screens[-1]
            workspace.set_search_results(tracks, index)
            workspace.update_player(track)
        else:
            self.push_screen(WorkspaceScreen(tracks, index))

    def action_library(self):
        self.push_screen(WorkspaceScreen())

    def action_playlists(self):
        self.notify("Playlists serão integradas na próxima parte.", title="Playlists")

    def action_visualizer(self):
        self.notify("Visualizador será integrado na próxima parte.", title="Visualizador")

    def action_settings(self):
        self.notify("Configurações serão integradas na próxima parte.", title="Configurações")


class MeloettaCLI:
    def __init__(self):
        self.app = MeloettaApp()

    def iniciar(self):
        try:
            self.app.run()
        finally:
            self.app.player.fechar()