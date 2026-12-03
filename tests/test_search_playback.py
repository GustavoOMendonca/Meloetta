import unittest
from unittest.mock import patch

from meloetta.audio.player import AudioPlayer
from meloetta.ui.cli import MeloettaApp, WorkspaceScreen


class FakeExtractor:
    def buscar_por_nome(self, term, max_resultados=10):
        return []

    @staticmethod
    def formatar_duracao(seconds):
        return f"{seconds // 60:02d}:{seconds % 60:02d}"


class FakePlayer:
    def __init__(self):
        self.queue = []
        self.current_index = -1
        self.current_track = None
        self.state = "IDLE"

    def adicionar_fila(self, tracks, index):
        self.queue = list(tracks)
        self.current_index = index

    def tocar_faixa(self, track):
        self.current_track = track
        self.state = "LOADING"
        return True

    def progresso_segundos(self):
        return 0

    def alternar_play_pause(self):
        pass

    def ajustar_volume(self, delta):
        pass

    def tocar_proxima(self):
        return False

    def tocar_anterior(self):
        return False

    def fechar(self):
        pass


class SearchPlaybackTests(unittest.IsolatedAsyncioTestCase):
    def create_app(self):
        extractor = FakeExtractor()
        player = FakePlayer()
        with patch("meloetta.ui.cli.AudioExtractor", return_value=extractor), patch(
            "meloetta.ui.cli.AudioPlayer", return_value=player
        ):
            app = MeloettaApp()
        return app, player

    async def select_search_result(self, pilot, app):
        await pilot.press("f")
        modal = app.screen
        modal._populate_results([
            {
                "titulo": "Track",
                "duracao": 100,
                "link_original": "https://example.test/track",
            }
        ])
        await pilot.press("enter")
        await pilot.pause(0.1)

    async def test_enter_from_dashboard_opens_workspace_and_starts_track(self):
        app, player = self.create_app()

        async with app.run_test() as pilot:
            await self.select_search_result(pilot, app)

            self.assertIsInstance(app.screen, WorkspaceScreen)
            self.assertEqual(player.current_track["titulo"], "Track")
            self.assertEqual(player.queue, [player.current_track])

            player.state = "ERROR"
            player.last_error = "Download failed"
            await pilot.pause(0.1)
            player_message = str(app.screen.query_one("#player").render())
            self.assertIn("Download failed", player_message)

    async def test_enter_from_workspace_returns_to_same_workspace_and_starts_track(self):
        app, player = self.create_app()

        async with app.run_test() as pilot:
            await pilot.press("l")
            workspace = app.screen
            await self.select_search_result(pilot, app)

            self.assertIs(app.screen, workspace)
            self.assertEqual(player.current_track["titulo"], "Track")
            self.assertEqual(player.queue, [player.current_track])


class AudioPlayerDependencyTests(unittest.TestCase):
    def test_missing_ffmpeg_is_reported_without_starting_download(self):
        player = AudioPlayer.__new__(AudioPlayer)
        player.state = "LOADING"
        player.last_error = ""
        track = {"link_original": "https://example.test/track"}

        with patch("meloetta.audio.player.shutil.which", return_value=None), patch(
            "meloetta.audio.player.yt_dlp.YoutubeDL"
        ) as youtube_dl:
            player._download_and_play(track)

        self.assertEqual(player.state, "ERROR")
        self.assertIn("ffmpeg/ffprobe ausentes", player.last_error)
        youtube_dl.assert_not_called()


if __name__ == "__main__":
    unittest.main()
