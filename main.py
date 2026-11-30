"""
Ponto de Entrada Central e Orquestrador Unificado
Projeto: Banco 24 Horas
Linguagem de Programação 3 (LP3) - Universidade Estadual de Santa Cruz (UESC)
"""
import sys

from interface import cli
from entrada import Entrada


def main_cli() -> None:
    entrada = Entrada()
    while True:
        print("\n" + "=" * 60)
        print("          BANCO 24 HORAS - SISTEMA BANCÁRIO INTEGRADO")
        print("    Linguagem de Programação 3 - UESC (Ilhéus - Bahia)")
        print("=" * 60)
        print("Integrantes do Grupo:")
        print("  • Rafael Mota          • Arthur de Carvalho")
        print("  • André Felipe         • Rodrigo Freitas")
        print("  • Amanda Lopes")
        print("-" * 60)
        print("1. Portal do Cliente (Login / Cadastro / Transações)")
        print("2. Portal da Gerência (Aprovações / Contas / Gestão)")
        print("0. Encerrar o Sistema")
        print("=" * 60)
        print("Selecione uma opção: ", end="")

        match entrada.ler_opcao():
            case 1:
                cli.interface_login()
            case 2:
                cli.interface_gerente()
            case 0:
                print("\nEncerrando o Banco 24 Horas. Obrigado por utilizar nossos serviços!")
                break
            case _:
                print("\nOpção inválida! Escolha 1, 2 ou 0.")


def main() -> None:
    # Permite iniciar em modo cli com a flag --headless
    if "--headless" in sys.argv[1:]:
        main_cli()
        return

    try:
        from interface_grafica import IndisponivelGrafica, InterfaceGrafica
    except ImportError:
        print("Aviso: Não foi possível importar o tkinter.")
        print("Verifique a disponibilidade do backend Tk no seu sistema operacional.")
        print("Executando no modo terminal...\n")
        main_cli()
        return

    try:
        InterfaceGrafica().executar()
    except IndisponivelGrafica as erro:
        print(f"Não foi possível iniciar a interface gráfica: {erro}")
        print("Executando no modo terminal...\n")
        main_cli()


if __name__ == "__main__":
    main()