#!/usr/bin/python3

import sys

from interface_cli import Cli
from entrada import Entrada
from exececoes import IndisponivelGrafica


def main() -> None:
    # Permite iniciar em modo cli com a flag --headless
    if "--headless" in sys.argv[1:]:
        Cli().executar()
        return

    # Tenta iniciar a interface gráfica ou usa a cli se der errado 
    try:
        from interface_grafica import InterfaceGrafica
        InterfaceGrafica().executar()
        return
    except IndisponivelGrafica as erro:
        print("Não foi possível iniciar a interface gráfica:")
        print(erro)
        print("Executando no modo terminal...\n")
        Cli().executar()
        return

if __name__ == "__main__":
    main()