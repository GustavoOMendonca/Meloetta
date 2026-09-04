import yt_dlp

class AudioExtractor:
    def __init__(self):
        # Configurações otimizadas do yt-dlp para extrair apenas áudio
        self.ydl_opts = {
            'format': 'bestaudio/best',
            'quiet': True,
            'no_warnings': True,
            'default_search': 'ytsearch5:',  # Retorna até 5 resultados por padrão
            'extract_flat': False
        }

    def buscar_por_nome(self, termo_busca: str, max_resultados: int = 5) -> list[dict]:
        """
        Realiza a busca pelo nome da música/artista e retorna uma lista de dicionários com metadados.
        """
        opts = self.ydl_opts.copy()
        opts['default_search'] = f'ytsearch{max_resultados}:'

        resultados = []
        with yt_dlp.YoutubeDL(opts) as ydl:
            # Executa a busca sem fazer download dos arquivos
            info = ydl.extract_info(termo_busca, download=False)
            
            if 'entries' in info:
                for entry in info['entries']:
                    if entry:
                        resultados.append({
                            'id': entry.get('id'),
                            'titulo': entry.get('title'),
                            'duracao': entry.get('duration', 0),
                            'stream_url': entry.get('url'),
                            'link_original': entry.get('webpage_url')
                        })
        return resultados

    @staticmethod
    def formatar_duracao(segundos: int) -> str:
        """
        Converte a duração em segundos para o formato minutos:segundos (MM:SS).
        """
        minutos = segundos // 60
        seg_restantes = segundos % 60
        return f"{minutos:02d}:{seg_restantes:02d}"