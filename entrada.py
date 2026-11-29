"""Leitura e sanitização de dados no terminal, compartilhada pelos menus."""
import re
from getpass import getpass
from cliente import Cliente


class Entrada:
    """Encapsula toda a leitura de dados digitados pelo usuário no terminal."""

    def __init__(self) -> None:
        """Não guarda estado por enquanto; existe para seguir o padrão das demais classes."""

    def ler_dados_cliente(self) -> Cliente:
        """Pede os dados do cadastro. Lança ValueError se algum for inválido."""
        print("Informe os seguintes dados:")
        nome = input("\tNome: ").strip()
        cpf = input("\tCPF: ").strip()
        telefone = input("\tTelefone (com DDD): ").strip()
        email = input("\tE-mail: ").strip()
        senha = getpass("\tSenha (mín. 6 caracteres): ")
        confirmacao = getpass("\tConfirme a senha: ")

        if senha != confirmacao:
            raise ValueError("As senhas não conferem.")

        return Cliente(nome, cpf, telefone, email, senha)

    def ler_cpf_senha(self) -> tuple[str, str]:
        """Lê CPF e senha de forma mascarada."""
        cpf = re.sub(r"\D", "", input("\tCPF: "))
        senha = getpass("\tSenha: ")
        return cpf, senha

    def ler_cpf_cliente(self, mensagem: str = "\tInforme o CPF do cliente: ") -> str:
        """Lê apenas o CPF sanitizado (apenas números)."""
        return re.sub(r"\D", "", input(mensagem))

    def ler_opcao(self) -> int | None:
        """Lê uma opção inteira do menu ou retorna None em caso de entrada não-numérica."""
        try:
            return int(input().strip())
        except ValueError:
            return None

    def ler_valor(self, mensagem: str = "\tValor (R$): ") -> float:
        """Lê um valor monetário positivo, aceitando ponto ou vírgula decimal."""
        texto = input(mensagem).strip().replace(",", ".")
        try:
            val = float(texto)
        except ValueError:
            raise ValueError("Valor monetário inválido. Digite um número como 100.00 ou 100,50.")
        if val <= 0:
            raise ValueError("O valor deve ser estritamente maior que zero.")
        return val