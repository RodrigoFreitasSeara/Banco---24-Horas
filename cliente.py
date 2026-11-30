from __future__ import annotations
import re
from typing import TYPE_CHECKING
from seguranca import Seguranca

# Para evitar importação circular
if TYPE_CHECKING:
    from conta import Conta

class Cliente:
    # Atributo de classe: compartilhado, não é gravado no pickle de cada cliente
    _seguranca = Seguranca()

    def __init__(self, nome: str, cpf: str, telefone: str, email: str, senha: str):
        # atribuindo sem apara que o python valide o objeto na criaçao
        self.nome = nome
        self.cpf = cpf
        self.telefone = telefone
        self.email = email
        self.definir_senha(senha)
        self._contas: list[Conta] = []

    # NOME
    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, valor: str):
        if not valor or not valor.strip():
            raise ValueError("O nome não pode estar vazio.")
        self._nome = valor.strip().title()

    # CPF 
    @property
    def cpf(self) -> str:
        return self._cpf

    @cpf.setter
    def cpf(self, valor: str):
        # Remove qualquer caractere que não seja número (ex: pontos e traços)
        cpf_limpo = re.sub(r'\D', '', valor)
        if len(cpf_limpo) != 11:
            raise ValueError("O CPF deve conter exatamente 11 dígitos numéricos.")
        self._cpf = cpf_limpo

    # TELEFONE 
    @property
    def telefone(self) -> str:
        return self._telefone

    @telefone.setter
    def telefone(self, valor: str):
        tel_limpo = re.sub(r'\D', '', valor)
        if len(tel_limpo) < 10 or len(tel_limpo) > 11:
            raise ValueError("Telefone inválido. Insira o DDD e o número.")
        self._telefone = tel_limpo

    #  E-MAIL 
    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, valor: str):
        valor_limpo = valor.strip().lower()
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", valor_limpo):
            raise ValueError("E-mail com formato inválido.")
        self._email = valor_limpo

    #  SENHA (nunca guardada em texto puro; só o hash)
    def definir_senha(self, senha: str):
        if len(senha) < 6:
            raise ValueError("A senha deve ter pelo menos 6 caracteres para a segurança do banco.")
        self._senha_hash = self._seguranca.gerar_hash_senha(senha)

    def verificar_senha(self, senha: str) -> bool:
        return self._seguranca.verificar_senha(senha, self._senha_hash)

    #  CONTAS ASSOCIADAS
    @property
    def contas(self) -> list[Conta]:
        """Retorna uma cópia da lista de contas vinculadas ao cliente."""
        return list(self._contas)

    def adicionar_conta(self, conta: Conta) -> None:
        if conta not in self._contas:
            self._contas.append(conta)

    def remover_conta(self, conta: Conta) -> None:
        if conta in self._contas:
            self._contas.remove(conta)

    # Identidade baseada no CPF
    def __eq__(self, outro: object) -> bool:
        if isinstance(outro, Cliente):
            return self.cpf == outro.cpf
        return False

    def __hash__(self) -> int:
        return hash(self.cpf)

    # --- REPRESENTAÇÃO ---
    def __repr__(self) -> str:
        return (
            f"Cliente(nome={self.nome!r}, "
            f"cpf={self.cpf!r}, "
            f"telefone={self.telefone!r}, "
            f"email={self.email!r})"
            # A senha nao esta aqui por conta de segurança
        )

class Clientes:
    """ Classe para controle de todos os clientes do sistema"""

    def __init__(self):
        self._clientes: dict[str, Cliente] = {}

    def add(self, cliente: Cliente) -> None:
        if cliente.cpf in self._clientes:
            raise ValueError(f"Cliente com CPF {cliente.cpf} já cadastrado.")
        self._clientes[cliente.cpf] = cliente

    def get(self, cpf: str) -> Cliente | None:
        """Operação GET para recuperar o cliente ou None se não existir."""
        return self._clientes.get(cpf)

    def delete(self, cpf: str) -> bool:
        if cpf in self._clientes:
            del self._clientes[cpf]
            return True
        return False

    def list(self) -> list[Cliente]:
        """Retorna uma cópia da lista de clientes"""
        return list(self._clientes.values())

    def __len__(self) -> int:
        return len(self._clientes)

    def __iter__(self):
        return iter(self._clientes.values())