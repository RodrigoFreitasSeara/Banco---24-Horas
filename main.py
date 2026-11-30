"""
Ponto de Entrada Central e Orquestrador Unificado
Projeto: Banco 24 Horas
Linguagem de Programação 3 (LP3) - Universidade Estadual de Santa Cruz (UESC)
"""
import sys

from interface_cli import Cli
from entrada import Entrada


def main() -> None:
    # Permite iniciar em modo cli com a flag --headless
    if "--headless" in sys.argv[1:]:
        Cli().executar()
        return

    # Erro de importação do tkinter
    try:
        from interface_grafica import IndisponivelGrafica, InterfaceGrafica
    except ImportError:
        print("Aviso: Não foi possível importar o tkinter.")
        print("Verifique a disponibilidade do backend Tk no seu sistema operacional.")
        print("Executando no modo terminal...\n")
        Cli().executar()
        return

    # Erro interno
    try:
        InterfaceGrafica().executar()
    except IndisponivelGrafica as erro:
        print(f"Não foi possível iniciar a interface gráfica: {erro}")
        print("Executando no modo terminal...\n")
        Cli().executar()


if __name__ == "__main__":
    main()