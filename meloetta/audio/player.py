import os
import shutil
import tempfile
import threading
import time

import pygame
import yt_dlp


class AudioPlayer:
    def __init__(self):
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=2048)
        pygame.init()
        pygame.mixer.init()
        pygame.mixer.music.set_volume(0.75)

        self.current_track = None
        self.current_file = None
        self.queue = []
        self.current_index = -1
        self.volume = 75
        self.state = "IDLE"
        self.started_at = 0.0
        self.pause_offset = 0.0

    def adicionar_fila(self, tracks: list[dict], start_index: int = 0):
        self.queue = list(tracks)
        self.current_index = max(0, min(start_index, len(self.queue) - 1))

    def tocar_faixa(self, track: dict):
        if not track:
            return False

        self.queue = [track] if not self.queue else self.queue
        if track not in self.queue:
            self.queue.insert(self.current_index + 1, track)
            self.current_index += 1
        else:
            self.current_index = self.queue.index(track)

        self.current_track = track
        self.state = "LOADING"
        self.last_error = ""
        threading.Thread(target=self._download_and_play, args=(track,), daemon=True).start()
        return True

    def _download_and_play(self, track: dict):
        self.state = "LOADING"
        try:
            missing_tools = [
                tool for tool in ("ffmpeg", "ffprobe")
                if shutil.which(tool) is None
            ]
            if missing_tools:
                raise RuntimeError(
                    "ffmpeg/ffprobe ausentes. Instale FFmpeg e adicione ambos ao PATH."
                )

            temp_dir = tempfile.mkdtemp(prefix="meloetta_")
            output_template = os.path.join(temp_dir, "audio.%(ext)s")
            output_file = os.path.join(temp_dir, "audio.mp3")
            options = {
                "format": "bestaudio/best",
                "outtmpl": output_template,
                "quiet": True,
                "no_warnings": True,
                "noprogress": True,
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }],
            }

            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([track["link_original"]])

            if not os.path.exists(output_file):
                raise FileNotFoundError("O arquivo MP3 temporário não foi criado")

            self._stop_without_cleanup()
            pygame.mixer.music.load(output_file)
            pygame.mixer.music.play()

            if self.current_file and os.path.isdir(os.path.dirname(self.current_file)):
                old_dir = os.path.dirname(self.current_file)
                if old_dir != temp_dir:
                    try:
                        shutil.rmtree(old_dir, ignore_errors=True)
                    except Exception:
                        pass

            self.current_file = output_file
            self.current_track = track
            self.state = "PLAYING"
            self.started_at = time.monotonic()
            self.pause_offset = 0.0
        except Exception as error:
            self.state = "ERROR"
            self.last_error = str(error)

    def alternar_play_pause(self):
        if self.state == "PLAYING":
            pygame.mixer.music.pause()
            self.pause_offset = self.progresso_segundos()
            self.state = "PAUSED"
        elif self.state == "PAUSED":
            pygame.mixer.music.unpause()
            self.started_at = time.monotonic() - self.pause_offset
            self.state = "PLAYING"

    def pausar(self):
        if self.state == "PLAYING":
            pygame.mixer.music.pause()
            self.pause_offset = self.progresso_segundos()
            self.state = "PAUSED"

    def retomar(self):
        if self.state == "PAUSED":
            pygame.mixer.music.unpause()
            self.started_at = time.monotonic() - self.pause_offset
            self.state = "PLAYING"

    def definir_volume(self, volume: int):
        self.volume = max(0, min(100, volume))
        pygame.mixer.music.set_volume(self.volume / 100)

    def ajustar_volume(self, delta: int):
        self.definir_volume(self.volume + delta)

    def progresso_segundos(self) -> float:
        if self.state == "PLAYING":
            return time.monotonic() - self.started_at
        if self.state == "PAUSED":
            return self.pause_offset
        return 0.0

    def tocar_proxima(self):
        if not self.queue or self.current_index >= len(self.queue) - 1:
            return False
        self.current_index += 1
        return self.tocar_faixa(self.queue[self.current_index])

    def tocar_anterior(self):
        if not self.queue or self.current_index <= 0:
            return False
        self.current_index -= 1
        return self.tocar_faixa(self.queue[self.current_index])

    def _stop_without_cleanup(self):
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()

    def parar(self):
        self._stop_without_cleanup()
        self.state = "IDLE"
        self.current_track = None
        self.current_index = -1
        self.pause_offset = 0.0
        self._limpar_audio_atual()

    def _limpar_audio_atual(self):
        if self.current_file:
            old_dir = os.path.dirname(self.current_file)
            self.current_file = None
            try:
                import shutil
                shutil.rmtree(old_dir, ignore_errors=True)
            except Exception:
                pass

    def fechar(self):
        self.parar()
        pygame.mixer.quit()
        pygame.quit()
