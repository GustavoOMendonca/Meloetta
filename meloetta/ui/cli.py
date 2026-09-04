import sys
from meloetta.audio.extractor import AudioExtractor

class MeloettaCLI:
    def __init__(self):
        self.extractor = AudioExtractor()

    def exibir_cabecalho(self):
        print("=" * 45)
        print("         🎵 MELOETTA MUSIC PLAYER 🎵        ")
        print("=" * 45)

    def exibir_menu(self):
        print("\n--- MENU PRINCIPAL ---")
        print("1. Buscar e Selecionar Música")
        print("2. Ver Histórico (Em breve)")
        print("3. Gerenciar Playlists (Em breve)")
        print("0. Sair")

    def executar_busca(self):
        termo = input("\n🔎 Digite o nome da música ou artista: ").strip()
        if not termo:
            print("⚠️ O termo de busca não pode ser vazio.")
            return

        print("\n⏳ Buscando faixas no YouTube...")
        resultados = self.extractor.buscar_por_nome(termo, max_resultados=5)

        if not resultados:
            print("❌ Nenhuma música encontrada.")
            return

        print("\n--- RESULTADOS ENCONTRADOS ---")
        for idx, faixa in enumerate(resultados, start=1):
            duracao = self.extractor.formatar_duracao(faixa['duracao'])
            print(f"{idx}. {faixa['titulo']} [{duracao}]")

        print("0. Voltar ao menu principal")

        opcao = input("\n Escolha o número da música para tocar: ").strip()
        if opcao == "0" or not opcao.isdigit():
            return

        escolha = int(opcao) - 1
        if 0 <= escolha < len(resultados):
            musica_selecionada = resultados[escolha]
            print(f"\n▶ Selecionada: {musica_selecionada['titulo']}")
            print(f"🔗 Stream URL: {musica_selecionada['stream_url'][:60]}...")
            # Na próxima fase, passaremos a stream_url para o player.py!
        else:
            print(" Opção inválida.")

    def iniciar(self):
        self.exibir_cabecalho()
        while True:
            self.exibir_menu()
            opcao = input("\nEscolha uma opção: ").strip()

            if opcao == "1":
                self.executar_busca()
            elif opcao == "2":
                print("\n🚧 Recursos do histórico serão adicionados no módulo de banco de dados (SQLite).")
            elif opcao == "3":
                print("\n🚧 Recursos de playlists serão adicionados no módulo de banco de dados (SQLite).")
            elif opcao == "0":
                print("\nSaindo do Meloetta... Até mais! ")
                sys.exit(0)
            else:
                print("\ Opção inválida! Tente novamente.")