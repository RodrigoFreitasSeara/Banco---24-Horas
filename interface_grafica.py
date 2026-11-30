"""Interface gráfica do Banco 24 Horas construída exclusivamente com widgets ttk."""
from __future__ import annotations

import re
import tkinter as tk
from decimal import Decimal
from typing import Callable

from tkinter import ttk

from cliente import Cliente
from conta import Conta
from controladora import BancoControlador, control
from solicitacao import Solicitacao, Status

Tela = tuple[str, Callable[[ttk.Frame], None]]


class IndisponivelGrafica(Exception):
    """Sinaliza que o ambiente não conseguiu criar a janela Tk."""


class InterfaceGrafica:
    """Apresentação gráfica que consome a mesma fachada BancoControlador do CLI."""

    def __init__(self, controlador: BancoControlador = control) -> None:
        self.ctrl = controlador
        try:
            self.root = tk.Tk()
        except tk.TclError as erro:
            raise IndisponivelGrafica(str(erro)) from erro

        self.root.title("Banco 24 Horas - Sistema Bancário Integrado")
        self.root.geometry("920x640")
        self.root.minsize(760, 520)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        cabecalho = ttk.Frame(self.root, padding=(18, 12))
        cabecalho.grid(row=0, column=0, sticky="ew")
        self._titulo = ttk.Label(
            cabecalho, text="BANCO 24 HORAS", font=("TkDefaultFont", 16, "bold")
        )
        self._titulo.pack(anchor="w")
        ttk.Label(
            cabecalho, text="Linguagem de Programação 3 - UESC (Ilhéus - Bahia)"
        ).pack(anchor="w")

        self._corpo = ttk.Frame(self.root, padding=(18, 8))
        self._corpo.grid(row=1, column=0, sticky="nsew")
        self._corpo.columnconfigure(0, weight=1)
        self._corpo.rowconfigure(0, weight=1)

        self._mensagem = ttk.Label(
            self.root, text="", padding=(18, 8), anchor="w", wraplength=880
        )
        self._mensagem.grid(row=2, column=0, sticky="ew")

        self._pilha: list[Tela] = []
        self._tela: Tela | None = None
        self._conteudo: ttk.Frame | None = None

    def executar(self) -> None:
        self._ir_para("Banco 24 Horas", self._tela_inicial)
        self.root.mainloop()

    def _ir_para(
        self,
        titulo: str,
        construtor: Callable[[ttk.Frame], None],
        *,
        registrar: bool = True,
        mensagem: str = "",
        erro: bool = False,
    ) -> None:
        if registrar and self._tela is not None:
            self._pilha.append(self._tela)
        if self._conteudo is not None:
            self._conteudo.destroy()

        self._definir_mensagem(mensagem, erro)
        self._titulo.config(text=titulo)

        frame = ttk.Frame(self._corpo)
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        self._conteudo = frame
        self._tela = (titulo, construtor)
        construtor(frame)

    def _nova_sessao(
        self,
        titulo: str,
        construtor: Callable[[ttk.Frame], None],
        mensagem: str = "",
    ) -> None:
        self._pilha.clear()
        self._ir_para(titulo, construtor, registrar=False, mensagem=mensagem)

    def _reiniciar(self) -> None:
        self._nova_sessao("Banco 24 Horas", self._tela_inicial)

    def _voltar(self) -> None:
        if self._pilha:
            titulo, construtor = self._pilha.pop()
            self._ir_para(titulo, construtor, registrar=False)
        else:
            self._reiniciar()

    def _definir_mensagem(self, texto: str, erro: bool = False) -> None:
        self._mensagem.config(
            text=texto, foreground="#b00020" if erro else "#1b6b2f"
        )

    def _acoes(
        self,
        pai: ttk.Frame,
        botoes: list[tuple[str, Callable[[], None]]],
        *,
        vertical: bool = False,
    ) -> None:
        area = ttk.Frame(pai)
        area.pack(fill="x", pady=10)
        for texto, comando in botoes:
            if vertical:
                ttk.Button(area, text=texto, command=comando, width=46).pack(pady=4)
            else:
                ttk.Button(area, text=texto, command=comando).pack(
                    side="left", padx=(0, 8), pady=4
                )

    def _campo(
        self, pai: tk.Misc, rotulo: str, *, secreto: bool = False, linha: int = 0
    ) -> ttk.Entry:
        ttk.Label(pai, text=rotulo).grid(
            row=linha, column=0, sticky="w", padx=(0, 10), pady=4
        )
        entrada = ttk.Entry(pai, width=40, show="•" if secreto else "")
        entrada.grid(row=linha, column=1, sticky="ew", pady=4)
        return entrada

    def _tabela(
        self,
        pai: ttk.Frame,
        colunas: tuple[tuple[str, str, int], ...],
        linhas: list[tuple],
        *,
        altura: int = 12,
        ids: list[str] | None = None,
    ) -> ttk.Treeview:
        area = ttk.Frame(pai)
        area.pack(fill="both", expand=True, pady=8)
        tree = ttk.Treeview(
            area, columns=[chave for chave, _, _ in colunas], show="headings", height=altura
        )
        for chave, titulo, largura in colunas:
            tree.heading(chave, text=titulo)
            tree.column(chave, width=largura, anchor="w")

        barra = ttk.Scrollbar(area, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=barra.set)
        tree.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")

        for indice, linha in enumerate(linhas):
            tree.insert(
                "", "end", iid=ids[indice] if ids is not None else None, values=linha
            )
        return tree

    @staticmethod
    def _cpf(texto: str) -> str:
        return re.sub(r"\D", "", texto)

    @staticmethod
    def _valor(texto: str) -> float:
        try:
            valor = float(texto.strip().replace(",", "."))
        except ValueError:
            raise ValueError("Valor monetário inválido. Digite um número como 100.00 ou 100,50.")
        if valor <= 0:
            raise ValueError("O valor deve ser estritamente maior que zero.")
        return valor

    def _tela_inicial(self, frame: ttk.Frame) -> None:
        ttk.Label(
            frame, text="Sistema bancário integrado com persistência em disco.", wraplength=680
        ).pack(anchor="w", pady=(4, 10))
        ttk.Label(
            frame,
            text="Equipe: Rafael Mota, Arthur de Carvalho, André Felipe, Rodrigo Freitas e Amanda Lopes.",
            wraplength=680,
        ).pack(anchor="w")
        ttk.Label(
            frame, text="Selecione uma opção:", font=("TkDefaultFont", 11, "bold")
        ).pack(anchor="w", pady=(16, 0))
        self._acoes(
            frame,
            [
                (
                    "Portal do Cliente (Login / Cadastro / Transações)",
                    lambda: self._ir_para("Portal do Cliente", self._tela_portal_cliente),
                ),
                (
                    "Portal da Gerência (Aprovações / Contas / Gestão)",
                    lambda: self._ir_para("Portal da Gerência", self._tela_portal_gerente),
                ),
                ("Encerrar o Sistema", self.root.destroy),
            ],
            vertical=True,
        )

    def _tela_portal_cliente(self, frame: ttk.Frame) -> None:
        ttk.Label(
            frame, text="Login ou cadastro para acessar suas contas.", wraplength=680
        ).pack(anchor="w", pady=(4, 10))
        self._acoes(
            frame,
            [
                (
                    "Fazer Login",
                    lambda: self._ir_para("Login do Cliente", self._tela_login_cliente),
                ),
                (
                    "Fazer Cadastro",
                    lambda: self._ir_para(
                        "Cadastro de Cliente",
                        lambda alvo: self._tela_cadastro(alvo, self._abrir_sessao_cliente),
                    ),
                ),
                ("Voltar", self._voltar),
            ],
            vertical=True,
        )

    def _tela_login_cliente(self, frame: ttk.Frame) -> None:
        formulario = ttk.LabelFrame(frame, text="Credenciais", padding=12)
        formulario.pack(fill="x", pady=8)
        formulario.columnconfigure(1, weight=1)
        cpf = self._campo(formulario, "CPF:", linha=0)
        senha = self._campo(formulario, "Senha:", secreto=True, linha=1)

        def entrar() -> None:
            cliente = self.ctrl.autenticar_cliente(self._cpf(cpf.get()), senha.get())
            if cliente is None:
                self._definir_mensagem("CPF ou senha inválidos.", erro=True)
                return
            self._abrir_sessao_cliente(cliente)

        self._acoes(frame, [("Entrar", entrar), ("Voltar", self._voltar)])

    def _tela_cadastro(
        self, frame: ttk.Frame, ao_cadastrar: Callable[[Cliente], None]
    ) -> None:
        ttk.Label(
            frame, text="Preencha os dados abaixo para criar um cliente.", wraplength=680
        ).pack(anchor="w")
        formulario = ttk.LabelFrame(frame, text="Dados do cliente", padding=12)
        formulario.pack(fill="x", pady=10)
        formulario.columnconfigure(1, weight=1)

        campos = (
            ("Nome", "nome", False),
            ("CPF", "cpf", False),
            ("Telefone (com DDD)", "telefone", False),
            ("E-mail", "email", False),
            ("Senha (mín. 6 caracteres)", "senha", True),
            ("Confirme a senha", "confirmacao", True),
        )
        entradas: dict[str, ttk.Entry] = {}
        for indice, (rotulo, chave, secreto) in enumerate(campos):
            entradas[chave] = self._campo(
                formulario, rotulo, secreto=secreto, linha=indice
            )

        def cadastrar() -> None:
            try:
                if entradas["senha"].get() != entradas["confirmacao"].get():
                    raise ValueError("As senhas não conferem.")
                cliente = Cliente(
                    entradas["nome"].get(),
                    self._cpf(entradas["cpf"].get()),
                    entradas["telefone"].get(),
                    entradas["email"].get(),
                    entradas["senha"].get(),
                )
                self.ctrl.cadastrar_cliente(cliente)
            except ValueError as erro:
                self._definir_mensagem(f"Erro no cadastro: {erro}", erro=True)
                return
            ao_cadastrar(cliente)

        self._acoes(frame, [("Cadastrar", cadastrar), ("Voltar", self._voltar)])

    def _abrir_sessao_cliente(self, cliente: Cliente) -> None:
        contas = self.ctrl.obter_contas_cliente(cliente)
        if not contas:
            self._nova_sessao(
                "Portal do Cliente",
                lambda frame: self._tela_cliente_sem_conta(frame, cliente),
            )
        elif len(contas) == 1:
            self._nova_sessao(
                "Sessão Bancária",
                lambda frame: self._tela_conta(frame, cliente, contas[0]),
            )
        else:
            self._nova_sessao(
                "Selecionar Conta",
                lambda frame: self._tela_selecionar_conta(frame, cliente, contas),
            )

    def _atualizar_sem_conta(
        self, cliente: Cliente, mensagem: str = "", erro: bool = False
    ) -> None:
        self._ir_para(
            "Portal do Cliente",
            lambda frame: self._tela_cliente_sem_conta(frame, cliente),
            registrar=False,
            mensagem=mensagem,
            erro=erro,
        )

    def _atualizar_conta(
        self,
        cliente: Cliente,
        conta: Conta,
        mensagem: str = "",
        erro: bool = False,
    ) -> None:
        self._pilha.clear()
        self._ir_para(
            "Sessão Bancária",
            lambda frame: self._tela_conta(frame, cliente, conta),
            registrar=False,
            mensagem=mensagem,
            erro=erro,
        )

    def _solicitar_abertura(
        self, cliente: Cliente, atualizar: Callable[[str, bool], None]
    ) -> None:
        try:
            solicitacao = self.ctrl.solicitar_abertura_conta(cliente)
        except ValueError as erro:
            atualizar(f"Aviso: {erro}", True)
            return
        atualizar(
            f"Solicitação nº {solicitacao.id} enviada com sucesso! "
            "Aguarde a análise da gerência.",
            False,
        )

    def _acompanhar_solicitacao(self, cliente: Cliente) -> None:
        solicitacao = self.ctrl.acompanhar_solicitacao(cliente)
        if solicitacao is None:
            self._definir_mensagem(
                "Nenhuma solicitação encontrada para o seu usuário.", erro=True
            )
            return
        self._ir_para(
            "Minha Solicitação",
            lambda frame: self._tela_status_solicitacao(frame, solicitacao),
        )

    def _tela_cliente_sem_conta(self, frame: ttk.Frame, cliente: Cliente) -> None:
        ttk.Label(
            frame,
            text=f"Usuário: {cliente.nome} (sem conta ativa)",
            font=("TkDefaultFont", 11, "bold"),
        ).pack(anchor="w", pady=(4, 10))

        def solicitar() -> None:
            self._solicitar_abertura(
                cliente,
                lambda mensagem, erro: self._atualizar_sem_conta(cliente, mensagem, erro),
            )

        self._acoes(
            frame,
            [
                ("Solicitar abertura de conta", solicitar),
                (
                    "Acompanhar minhas solicitações",
                    lambda: self._acompanhar_solicitacao(cliente),
                ),
                ("Desconectar", self._reiniciar),
            ],
            vertical=True,
        )

    def _tela_selecionar_conta(
        self, frame: ttk.Frame, cliente: Cliente, contas: list[Conta]
    ) -> None:
        ttk.Label(
            frame, text="Você possui mais de uma conta. Selecione qual deseja acessar:"
        ).pack(anchor="w", pady=(4, 10))
        escolha = ttk.Combobox(
            frame,
            state="readonly",
            width=56,
            values=[
                f"Conta nº {conta.numeroConta} - Saldo: R$ {float(conta.saldo):.2f}"
                for conta in contas
            ],
        )
        escolha.current(0)
        escolha.pack(anchor="w", pady=6)

        def acessar() -> None:
            conta = contas[escolha.current()]
            self._ir_para(
                "Sessão Bancária",
                lambda alvo: self._tela_conta(alvo, cliente, conta),
            )

        self._acoes(
            frame, [("Acessar conta", acessar), ("Desconectar", self._reiniciar)]
        )

    def _tela_status_solicitacao(
        self, frame: ttk.Frame, solicitacao: Solicitacao
    ) -> None:
        descricoes = {
            Status.PENDENTE: "EM ANÁLISE pela gerência.",
            Status.APROVADA: "APROVADA! Sua conta já está liberada.",
            Status.REJEITADA: "REJEITADA.",
        }
        ttk.Label(
            frame,
            text=f"Solicitação nº {solicitacao.id}",
            font=("TkDefaultFont", 11, "bold"),
        ).pack(anchor="w", pady=(4, 8))
        ttk.Label(
            frame,
            text=f"Status: {descricoes.get(solicitacao.status, solicitacao.status)}",
            wraplength=680,
        ).pack(anchor="w")
        ttk.Label(
            frame,
            text=f"Data: {solicitacao.dataSolicitacao:%d/%m/%Y %H:%M}",
        ).pack(anchor="w")
        if solicitacao.motivoRejeicao:
            ttk.Label(
                frame, text=f"Motivo: {solicitacao.motivoRejeicao}", wraplength=680
            ).pack(anchor="w", pady=(6, 0))
        self._acoes(frame, [("Voltar", self._voltar)])

    def _tela_pedidos(
        self, frame: ttk.Frame, cliente: Cliente, conta: Conta
    ) -> None:
        ttk.Label(
            frame,
            text="Solicite uma nova conta ou acompanhe o andamento da solicitação.",
            wraplength=680,
        ).pack(anchor="w", pady=(4, 10))

        def solicitar() -> None:
            self._solicitar_abertura(
                cliente,
                lambda mensagem, erro: self._ir_para(
                    "Solicitações",
                    lambda alvo: self._tela_pedidos(alvo, cliente, conta),
                    registrar=False,
                    mensagem=mensagem,
                    erro=erro,
                ),
            )

        self._acoes(
            frame,
            [
                ("Solicitar nova conta", solicitar),
                (
                    "Acompanhar solicitação",
                    lambda: self._acompanhar_solicitacao(cliente),
                ),
                ("Voltar", self._voltar),
            ],
            vertical=True,
        )

    def _tela_conta(self, frame: ttk.Frame, cliente: Cliente, conta: Conta) -> None:
        ttk.Label(
            frame,
            text=f"Conta nº {conta.numeroConta}",
            font=("TkDefaultFont", 12, "bold"),
        ).pack(anchor="w", pady=(4, 6))
        ttk.Label(
            frame, text=f"Titular: {cliente.nome} | Saldo: R$ {float(conta.saldo):.2f}"
        ).pack(anchor="w")
        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=12)
        self._acoes(
            frame,
            [
                (
                    "Consultar Extrato Completo",
                    lambda: self._ir_para(
                        "Extrato", lambda alvo: self._tela_extrato(alvo, conta)
                    ),
                ),
                (
                    "Realizar Depósito",
                    lambda: self._ir_para(
                        "Depósito",
                        lambda alvo: self._tela_operacao(alvo, cliente, conta, "deposito"),
                    ),
                ),
                (
                    "Realizar Saque",
                    lambda: self._ir_para(
                        "Saque",
                        lambda alvo: self._tela_operacao(alvo, cliente, conta, "saque"),
                    ),
                ),
                (
                    "Realizar Transferência",
                    lambda: self._ir_para(
                        "Transferência",
                        lambda alvo: self._tela_transferencia(alvo, cliente, conta),
                    ),
                ),
                (
                    "Solicitar Nova Conta / Acompanhar Solicitações",
                    lambda: self._ir_para(
                        "Solicitações",
                        lambda alvo: self._tela_pedidos(alvo, cliente, conta),
                    ),
                ),
                ("Desconectar (Logout)", self._reiniciar),
            ],
            vertical=True,
        )

    def _tela_extrato(self, frame: ttk.Frame, conta: Conta) -> None:
        ttk.Label(
            frame,
            text=f"Extrato - Conta nº {conta.numeroConta} - Titular: {conta.titular.nome}",
            font=("TkDefaultFont", 11, "bold"),
        ).pack(anchor="w", pady=(4, 8))

        linhas: list[tuple] = []
        saldo_acumulado = Decimal("0.00")
        for movimentacao in conta.historicoMovimentacoes:
            valor = Decimal(str(movimentacao.valor))
            if movimentacao.direcao == "Crédito":
                saldo_acumulado += valor
                sinal = "+"
            else:
                saldo_acumulado -= valor
                sinal = "-"
            linhas.append(
                (
                    movimentacao.data_hora,
                    movimentacao.tipo,
                    movimentacao.direcao,
                    f"{sinal} R$ {valor:.2f}",
                    f"R$ {saldo_acumulado:.2f}",
                )
            )

        self._tabela(
            frame,
            (
                ("data", "Data/Hora", 150),
                ("operacao", "Operação", 250),
                ("tipo", "Tipo", 80),
                ("valor", "Valor", 110),
                ("saldo", "Saldo Acumulado", 130),
            ),
            linhas,
            altura=15,
        )
        ttk.Label(
            frame,
            text=f"Saldo atual disponível: R$ {float(conta.saldo):.2f}",
            font=("TkDefaultFont", 10, "bold"),
        ).pack(anchor="w")
        self._acoes(frame, [("Voltar", self._voltar)])

    def _tela_operacao(
        self, frame: ttk.Frame, cliente: Cliente, conta: Conta, tipo: str
    ) -> None:
        rotulo = "Valor a depositar (R$):" if tipo == "deposito" else "Valor a sacar (R$):"
        formulario = ttk.LabelFrame(frame, text="Valor da operação", padding=12)
        formulario.pack(fill="x", pady=8)
        formulario.columnconfigure(1, weight=1)
        valor_entry = self._campo(formulario, rotulo)

        def confirmar() -> None:
            try:
                valor = self._valor(valor_entry.get())
                if tipo == "deposito":
                    self.ctrl.realizar_deposito(conta, valor)
                    mensagem = f"Depósito de R$ {valor:.2f} realizado com sucesso!"
                else:
                    self.ctrl.realizar_saque(conta, valor)
                    mensagem = f"Saque de R$ {valor:.2f} concluído com sucesso!"
            except ValueError as erro:
                self._definir_mensagem(f"Erro na operação: {erro}", erro=True)
                return
            self._atualizar_conta(cliente, conta, mensagem)

        self._acoes(frame, [("Confirmar", confirmar), ("Voltar", self._voltar)])

    def _tela_transferencia(
        self, frame: ttk.Frame, cliente: Cliente, conta: Conta
    ) -> None:
        formulario = ttk.LabelFrame(frame, text="Dados da transferência", padding=12)
        formulario.pack(fill="x", pady=8)
        formulario.columnconfigure(1, weight=1)
        destino_entry = self._campo(formulario, "Número da conta de destino:", linha=0)
        valor_entry = self._campo(formulario, "Valor a transferir (R$):", linha=1)

        def confirmar() -> None:
            try:
                numero = destino_entry.get().strip()
                if not numero.isdigit():
                    raise ValueError("Número de conta inválido.")
                destino = self.ctrl.obter_conta(int(numero))
                if destino is None:
                    raise ValueError("Conta de destino não encontrada.")
                valor = self._valor(valor_entry.get())
                self.ctrl.realizar_transferencia(conta, destino, valor)
            except ValueError as erro:
                self._definir_mensagem(f"Erro na transferência: {erro}", erro=True)
                return
            self._atualizar_conta(
                cliente,
                conta,
                f"Transferência de R$ {valor:.2f} realizada com sucesso para "
                f"Conta {destino.numeroConta} ({destino.titular.nome})!",
            )

        self._acoes(frame, [("Transferir", confirmar), ("Voltar", self._voltar)])

    def _tela_portal_gerente(self, frame: ttk.Frame) -> None:
        ttk.Label(frame, text="Acesso restrito à gerência.", wraplength=680).pack(
            anchor="w", pady=(4, 10)
        )
        formulario = ttk.LabelFrame(frame, text="Autenticação", padding=12)
        formulario.pack(fill="x", pady=8)
        formulario.columnconfigure(1, weight=1)
        senha = self._campo(formulario, "Senha de administrador:", secreto=True)

        def entrar() -> None:
            if senha.get() != "admin123":
                self._definir_mensagem(
                    "Acesso negado! Senha administrativa incorreta.", erro=True
                )
                return
            self._nova_sessao("Portal da Gerência", self._tela_gerente)

        self._acoes(frame, [("Entrar", entrar), ("Voltar", self._voltar)])

    def _voltar_gerente(self, cliente: Cliente | None = None) -> None:
        mensagem = (
            f"Cliente {cliente.nome} cadastrado com sucesso!" if cliente is not None else ""
        )
        self._nova_sessao("Portal da Gerência", self._tela_gerente, mensagem)

    def _tela_gerente(self, frame: ttk.Frame) -> None:
        self._acoes(
            frame,
            [
                (
                    "Cadastrar Cliente",
                    lambda: self._ir_para(
                        "Cadastro de Cliente",
                        lambda alvo: self._tela_cadastro(alvo, self._voltar_gerente),
                    ),
                ),
                (
                    "Abrir Conta",
                    lambda: self._ir_para("Abertura de Conta", self._tela_abrir_conta),
                ),
                (
                    "Remover Cliente",
                    lambda: self._ir_para(
                        "Remoção de Cliente", self._tela_remover_cliente
                    ),
                ),
                (
                    "Analisar Solicitações Pendentes",
                    lambda: self._ir_para(
                        "Solicitações Pendentes", self._tela_solicitacoes_pendentes
                    ),
                ),
                (
                    "Listar Todos os Clientes e Contas",
                    lambda: self._ir_para("Relatório Geral", self._tela_relatorio),
                ),
                ("Sair do Portal da Gerência", self._reiniciar),
            ],
            vertical=True,
        )

    def _tela_abrir_conta(self, frame: ttk.Frame) -> None:
        formulario = ttk.LabelFrame(frame, text="Cliente", padding=12)
        formulario.pack(fill="x", pady=8)
        formulario.columnconfigure(1, weight=1)
        cpf = self._campo(formulario, "Informe o CPF do cliente:")

        def abrir() -> None:
            cliente = self.ctrl.obter_cliente(self._cpf(cpf.get()))
            if cliente is None:
                self._definir_mensagem("Cliente não encontrado.", erro=True)
                return
            try:
                conta = self.ctrl.cadastrar_conta(cliente)
            except ValueError as erro:
                self._definir_mensagem(f"Erro na abertura de conta: {erro}", erro=True)
                return
            self._ir_para(
                "Abertura de Conta",
                self._tela_abrir_conta,
                registrar=False,
                mensagem=f"Conta nº {conta.numeroConta} aberta e vinculada ao cliente {cliente.nome}.",
            )

        self._acoes(frame, [("Abrir conta", abrir), ("Voltar", self._voltar)])

    def _tela_remover_cliente(self, frame: ttk.Frame) -> None:
        formulario = ttk.LabelFrame(frame, text="Cliente a remover", padding=12)
        formulario.pack(fill="x", pady=8)
        formulario.columnconfigure(1, weight=1)
        cpf = self._campo(formulario, "Informe o CPF do cliente:")

        def verificar() -> None:
            cliente = self.ctrl.obter_cliente(self._cpf(cpf.get()))
            if cliente is None:
                self._definir_mensagem("Cliente não encontrado.", erro=True)
                return
            self._ir_para(
                "Confirmar Remoção",
                lambda alvo: self._tela_confirmar_remocao(alvo, cliente),
            )

        self._acoes(frame, [("Verificar cliente", verificar), ("Voltar", self._voltar)])

    def _tela_confirmar_remocao(self, frame: ttk.Frame, cliente: Cliente) -> None:
        ttk.Label(
            frame,
            text=f"Confirma a remoção do cliente {cliente.nome} "
            f"(CPF: {cliente.cpf}) e de suas contas?",
            wraplength=680,
        ).pack(anchor="w", pady=(4, 10))

        def confirmar() -> None:
            try:
                self.ctrl.remover_cliente(cliente.cpf)
            except ValueError as erro:
                self._definir_mensagem(f"Erro: {erro}", erro=True)
                return
            self._nova_sessao(
                "Portal da Gerência",
                self._tela_gerente,
                "Cliente e suas contas foram removidos com sucesso.",
            )

        self._acoes(
            frame, [("Confirmar exclusão", confirmar), ("Cancelar", self._voltar)]
        )

    def _tela_solicitacoes_pendentes(self, frame: ttk.Frame) -> None:
        pendentes = self.ctrl.listar_solicitacoes_pendentes()
        if not pendentes:
            ttk.Label(
                frame, text="Nenhuma solicitação pendente no momento."
            ).pack(anchor="w", pady=(4, 10))
        else:
            ttk.Label(
                frame,
                text=f"Solicitações pendentes ({len(pendentes)}):",
                font=("TkDefaultFont", 11, "bold"),
            ).pack(anchor="w")
            tree = self._tabela(
                frame,
                (
                    ("id", "ID", 80),
                    ("cliente", "Cliente", 220),
                    ("cpf", "CPF", 140),
                    ("data", "Data", 150),
                ),
                [
                    (
                        solicitacao.id,
                        solicitacao.cliente.nome,
                        solicitacao.cliente.cpf,
                        f"{solicitacao.dataSolicitacao:%d/%m/%Y %H:%M}",
                    )
                    for solicitacao in pendentes
                ],
                ids=[str(solicitacao.id) for solicitacao in pendentes],
            )

            def analisar() -> None:
                selecionados = tree.selection()
                if not selecionados:
                    self._definir_mensagem(
                        "Selecione uma solicitação na lista para analisar.", erro=True
                    )
                    return
                solicitacao = next(
                    item for item in pendentes if str(item.id) == selecionados[0]
                )
                self._ir_para(
                    "Analisar Solicitação",
                    lambda alvo: self._tela_analisar(alvo, solicitacao),
                )

            self._acoes(frame, [("Analisar selecionada", analisar)])

        self._acoes(frame, [("Voltar", self._voltar)])

    def _tela_analisar(
        self, frame: ttk.Frame, solicitacao: Solicitacao
    ) -> None:
        ttk.Label(
            frame,
            text=f"Solicitação nº {solicitacao.id}",
            font=("TkDefaultFont", 11, "bold"),
        ).pack(anchor="w", pady=(4, 8))
        ttk.Label(
            frame,
            text=f"Cliente: {solicitacao.cliente.nome} (CPF: {solicitacao.cliente.cpf})",
        ).pack(anchor="w")
        ttk.Label(
            frame,
            text=f"Data: {solicitacao.dataSolicitacao:%d/%m/%Y %H:%M}",
        ).pack(anchor="w")

        def aprovar() -> None:
            try:
                conta = self.ctrl.aprovar_solicitacao(solicitacao)
            except ValueError as erro:
                self._definir_mensagem(f"Erro: {erro}", erro=True)
                return
            self._nova_sessao(
                "Portal da Gerência",
                self._tela_gerente,
                f"Solicitação APROVADA! Conta nº {conta.numeroConta} criada para "
                f"{solicitacao.cliente.nome}.",
            )

        self._acoes(
            frame,
            [
                ("Aprovar", aprovar),
                (
                    "Rejeitar",
                    lambda: self._ir_para(
                        "Rejeitar Solicitação",
                        lambda alvo: self._tela_rejeitar(alvo, solicitacao),
                    ),
                ),
                ("Voltar", self._voltar),
            ],
        )

    def _tela_rejeitar(
        self, frame: ttk.Frame, solicitacao: Solicitacao
    ) -> None:
        formulario = ttk.LabelFrame(frame, text="Justificativa", padding=12)
        formulario.pack(fill="x", pady=8)
        formulario.columnconfigure(1, weight=1)
        motivo = self._campo(formulario, "Motivo da rejeição (opcional):")

        def confirmar() -> None:
            texto = motivo.get().strip()
            self.ctrl.rejeitar_solicitacao(
                solicitacao, texto if texto else "(Não informado)"
            )
            self._nova_sessao(
                "Portal da Gerência",
                self._tela_gerente,
                "Solicitação REJEITADA.",
            )

        self._acoes(frame, [("Confirmar rejeição", confirmar), ("Voltar", self._voltar)])

    def _tela_relatorio(self, frame: ttk.Frame) -> None:
        clientes = self.ctrl.banco.clientes.list()
        if not clientes:
            ttk.Label(frame, text="Nenhum cliente cadastrado no sistema.").pack(
                anchor="w", pady=(4, 10)
            )
        else:
            linhas: list[tuple] = []
            for cliente in clientes:
                contas = self.ctrl.obter_contas_cliente(cliente)
                descricao = (
                    ", ".join(
                        f"Conta {conta.numeroConta} (R$ {float(conta.saldo):.2f})"
                        for conta in contas
                    )
                    if contas
                    else "(Sem contas ativas)"
                )
                linhas.append(
                    (cliente.nome, cliente.cpf, cliente.telefone, cliente.email, descricao)
                )
            self._tabela(
                frame,
                (
                    ("nome", "Nome", 170),
                    ("cpf", "CPF", 140),
                    ("telefone", "Telefone", 110),
                    ("email", "E-mail", 210),
                    ("contas", "Contas", 250),
                ),
                linhas,
                altura=16,
            )
        self._acoes(frame, [("Voltar", self._voltar)])
