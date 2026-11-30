import re
from decimal import Decimal

from cliente import Cliente
from conta import Conta
from controladora import BancoControlador, control
from solicitacao import Status
from seguranca import Seguranca
from exececoes import IndisponivelGrafica

class Pixel: 
    MARINHO = "#0A1733"
    FUNDO = "#EEF3FA"
    BRANCO = "#FFFFFF"
    AZUL = "#1654E8"
    TEXTO = "#10192D"
    SUAVE = "#475569"
    BORDA = "#CBD6E6"

# Tipos de dados que o padding do Tk suporta (tuplas de 1 a 4 inteiros)
PaddingTipo = (
    int
    | tuple[int]
    | tuple[int, int]
    | tuple[int, int, int]
    | tuple[int, int, int, int]
)

# Trata possíveis erros de importação do tkinter
try:
    import tkinter as tk
    from tkinter import ttk, messagebox, simpledialog
except ImportError as erro:
    raise IndisponivelGrafica(f"Tkinter não instalado no ambiente ({erro})") from erro

class InterfaceGrafica(tk.Tk):
    def __init__(self, controlador: BancoControlador = control):
        try:
            super().__init__()
        except tk.TclError as erro:
            raise IndisponivelGrafica(f"Ambiente sem servidor gráfico disponível ({erro})") from erro

        self.ctrl = controlador
        self.cliente: Cliente | None = None
        self.conta: Conta | None = None
        self.title("Banco 24 Horas · Sistema Bancário Integrado")
        self.geometry("1120x740")
        self.minsize(840, 670)
        self.configure(bg=Pixel.FUNDO)
        self._estilos()
        self.inicio()

    def _estilos(self):
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        estilo.configure(".", font=("Arial", 11), foreground=Pixel.TEXTO)
        for nome, cor, texto in (
            ("Fundo", Pixel.FUNDO, Pixel.TEXTO), ("Cartao", Pixel.BRANCO, Pixel.TEXTO),
            ("Barra", Pixel.MARINHO, Pixel.BRANCO), ("Saldo", Pixel.AZUL, Pixel.BRANCO),
        ):
            estilo.configure(f"{nome}.TFrame", background=cor)
            estilo.configure(f"{nome}.TLabel", background=cor, foreground=texto)
            estilo.configure(f"{nome}.Titulo.TLabel", background=cor, foreground=texto,
                             font=("Arial", 24, "bold"))
            estilo.configure(f"{nome}.Subtitulo.TLabel", background=cor, foreground=texto,
                             font=("Arial", 15, "bold"))
        estilo.configure("Ajuda.TLabel", background=Pixel.FUNDO, foreground=Pixel.SUAVE)
        estilo.configure("Erro.TLabel", background=Pixel.BRANCO, foreground="#A4262C")
        estilo.configure("TButton", padding=(13, 9))
        estilo.configure("Primario.TButton", background=Pixel.AZUL, foreground=Pixel.BRANCO,
                         bordercolor=Pixel.AZUL, lightcolor=Pixel.AZUL, darkcolor=Pixel.AZUL)
        estilo.map("Primario.TButton", background=[("disabled", "#657898"), ("active", "#1244BE")])
        estilo.configure("Contorno.TButton", background=Pixel.BRANCO, foreground="#1547BD",
                         bordercolor=Pixel.AZUL, lightcolor=Pixel.BRANCO, darkcolor=Pixel.BRANCO)
        estilo.map("Contorno.TButton", background=[("active", "#E3EDFF")])
        estilo.configure("Nav.TButton", background=Pixel.MARINHO, foreground=Pixel.BRANCO, anchor="w",
                         bordercolor=Pixel.MARINHO, lightcolor=Pixel.MARINHO, darkcolor=Pixel.MARINHO)
        estilo.map("Nav.TButton", background=[("active", "#183662")])
        estilo.configure("NavAtivo.TButton", background=Pixel.AZUL, foreground=Pixel.BRANCO,
                         anchor="w", bordercolor=Pixel.AZUL, lightcolor=Pixel.AZUL, darkcolor=Pixel.AZUL)
        estilo.configure("TEntry", padding=7, fieldbackground=Pixel.BRANCO)
        estilo.configure("TCombobox", padding=6)
        estilo.configure("Treeview", rowheight=34, background=Pixel.BRANCO,
                         fieldbackground=Pixel.BRANCO, bordercolor=Pixel.BORDA)
        estilo.configure("Treeview.Heading", background="#E6EDF7",
                         font=("Arial", 10, "bold"), padding=7)
        estilo.map("Treeview", background=[("selected", Pixel.AZUL)], foreground=[("selected", Pixel.BRANCO)])

    @staticmethod
    def _retangulo_arredondado(canvas, x1, y1, x2, y2, raio, **cores):
        pontos = (
            x1 + raio, y1, x2 - raio, y1, x2, y1, x2, y1 + raio,
            x2, y2 - raio, x2, y2, x2 - raio, y2, x1 + raio, y2,
            x1, y2, x1, y2 - raio, x1, y1 + raio, x1, y1,
        )
        canvas.create_polygon(pontos, smooth=True, splinesteps=24, **cores)


    @staticmethod
    def _reais(valor):
        texto = f"{valor:,.2f}".translate(str.maketrans(",.", ".,"))
        return f"R$ {texto}"


    @staticmethod
    def _valor_monetario(texto):
        texto = texto.strip()
        if not re.fullmatch(r"[0-9]{1,12}(?:[,.][0-9]{1,2})?", texto):
            raise ValueError("Digite um valor como 100 ou 100,50.")
        valor = float(texto.replace(",", "."))
        if valor <= 0:
            raise ValueError("O valor deve ser maior que zero.")
        return valor

    @staticmethod
    def _botao(area, texto, acao, estilo="Primario"):
        return ttk.Button(area, text=texto, command=acao, style=f"{estilo}.TButton")

    @staticmethod
    def _texto(area, texto, estilo="Cartao", **kwargs):
        return ttk.Label(area, text=texto, style=f"{estilo}.TLabel", **kwargs)

    @staticmethod
    def _cartao(area, padding: PaddingTipo = 20):
        moldura = ttk.Frame(area, style="Fundo.TFrame")
        moldura.columnconfigure(0, weight=1)
        moldura.rowconfigure(0, weight=1)
        fundo = tk.Canvas(moldura, width=1, height=1, background=Pixel.FUNDO, highlightthickness=0)
        fundo.grid(row=0, column=0, sticky="nsew")
        corpo = ttk.Frame(moldura, style="Cartao.TFrame", padding=padding)
        corpo.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        def desenhar(evento):
            fundo.delete("all")
            if evento.width > 24 and evento.height > 24:
                InterfaceGrafica._retangulo_arredondado(fundo, 1, 1, evento.width - 2, evento.height - 2,
                                      14, fill=Pixel.BRANCO, outline=Pixel.BORDA)

        fundo.bind("<Configure>", desenhar)
        return moldura, corpo

    def _pagina(self, portal="", menu=(), ativa="", capa=False):
        for filho in self.winfo_children():
            filho.destroy()
        largura = 305 if capa else 200
        barra = ttk.Frame(self, width=largura, style="Barra.TFrame")
        barra.pack(side="left", fill="y")
        barra.pack_propagate(False)
        if capa:
            arte = tk.Canvas(barra, background=Pixel.MARINHO, highlightthickness=0)
            arte.pack(fill="both", expand=True)
            arte.bind("<Configure>", self._desenhar_capa)
        else:
            marca = ttk.Frame(barra, padding=(17, 25, 12, 16), style="Barra.TFrame")
            marca.pack(fill="x")
            self._texto(marca, "24", "Saldo.Subtitulo", padding=(9, 5)).pack(side="left")
            self._texto(marca, "Banco\n24 Horas", "Barra", justify="left",
                        font=("Arial", 13, "bold")).pack(side="left", padx=9)
            self._texto(barra, portal.upper(), "Barra", wraplength=165,
                        font=("Arial", 10, "bold")).pack(anchor="w", padx=18, pady=(3, 22))
            for nome, acao in menu:
                estilo = "NavAtivo" if nome == ativa else "Nav"
                self._botao(barra, nome, acao, estilo).pack(fill="x", padx=12, pady=3)
            self._texto(barra, "Projeto acadêmico · UESC", "Barra",
                        font=("Arial", 9)).pack(side="bottom", pady=17)
        area = ttk.Frame(self, padding=(26, 21), style="Fundo.TFrame")
        area.pack(side="left", fill="both", expand=True)
        return area

    def _desenhar_capa(self, evento):
        c = evento.widget
        w, h = evento.width, evento.height
        c.delete("all")
        for raio, cor in ((350, "#102651"), (285, "#112E68"), (215, "#15458B"), (145, "#11336A")):
            c.create_oval(w-raio, h-raio, w+raio, h+raio, fill=cor, outline="")
        InterfaceGrafica._retangulo_arredondado(c, w/2-46, 84, w/2+46, 176, 20, fill=Pixel.AZUL, outline="")
        c.create_text(w/2, 130, text="24", fill=Pixel.BRANCO, font=("Arial", 43, "bold"))
        c.create_text(w/2, 215, text="Banco 24 Horas", fill=Pixel.BRANCO,
                      font=("Arial", 22, "bold"))
        c.create_text(24, h-36, text="Projeto acadêmico · UESC", anchor="w",
                      fill=Pixel.BRANCO, font=("Arial", 12))

    def _cabecalho(self, area, titulo, descricao):
        self._texto(area, titulo, "Fundo.Titulo").pack(anchor="w")
        self._texto(area, descricao, "Ajuda", wraplength=540).pack(anchor="w", pady=(4, 17))

    def inicio(self):
        self.cliente = self.conta = None
        area = self._pagina(capa=True)
        rodape = ttk.Frame(area, style="Fundo.TFrame")
        rodape.pack(side="bottom", fill="x")
        ttk.Separator(rodape).pack(fill="x", pady=10)
        self._botao(rodape, "Sobre o projeto", self.sobre, "Contorno").pack(side="left")
        self._botao(rodape, "Encerrar sistema", self.destroy, "Contorno").pack(side="right")
        centro = ttk.Frame(area, style="Fundo.TFrame")
        centro.pack(fill="x", expand=True)
        titulo = self._texto(centro, "Bem-vindo ao Banco 24 Horas", "Fundo.Titulo",
                             justify="center", anchor="center", font=("Arial", 29, "bold"))
        titulo.pack(fill="x")
        centro.bind("<Configure>", lambda e: titulo.configure(wraplength=e.width))
        self._texto(centro, "Escolha como deseja acessar o sistema.", "Ajuda",
                    font=("Arial", 15)).pack(pady=(8, 30))
        paineis = ttk.Frame(centro, style="Fundo.TFrame")
        paineis.pack(fill="x")
        for i, (nome, resumo, rotulo, acao) in enumerate((
            ("Portal do Cliente", "Acesse sua conta, faça seu cadastro e realize transações.",
             "Acessar portal", self.login_cliente),
            ("Portal da Gerência", "Analise solicitações e gerencie contas.",
             "Acessar gerência", self.login_gerencia),
        )):
            paineis.columnconfigure(i, weight=1, uniform="portal")
            moldura, card = self._cartao(paineis, (14, 27))
            moldura.grid(row=0, column=i, sticky="nsew", padx=5)
            icone = tk.Canvas(card, width=66, height=70, bg=Pixel.BRANCO, highlightthickness=0)
            icone.pack(pady=(0, 10))
            if i == 0:
                icone.create_polygon(10, 24, 50, 12, 55, 26, outline=Pixel.AZUL, fill="", width=3)
                icone.create_rectangle(9, 25, 56, 53, outline=Pixel.AZUL, width=3)
                icone.create_oval(43, 36, 49, 42, fill=Pixel.AZUL, outline="")
            else:
                icone.create_polygon(33, 8, 54, 18, 52, 35, 45, 46, 33, 54, 21, 46,
                                     14, 35, 12, 18, outline=Pixel.AZUL, fill="", width=3)
            titulo = self._texto(card, nome, "Cartao.Subtitulo", wraplength=190, justify="center")
            titulo.pack()
            descricao = self._texto(card, resumo, wraplength=190, justify="center",
                                    font=("Arial", 13))
            descricao.pack(pady=(8, 16))
            card.bind("<Configure>", lambda e, t=titulo, d=descricao: (
                t.configure(wraplength=max(1, e.width-24)),
                d.configure(wraplength=max(1, e.width-24)),
            ))
            estilo = "Primario" if i == 0 else "Contorno"
            self._botao(card, rotulo, acao, estilo).pack(side="bottom", fill="x")

    def sobre(self):
        messagebox.showinfo("Sobre o projeto", "Banco 24 Horas\nLinguagem de Programação 3 · UESC\n\n"
                            "Rafael Mota, Arthur de Carvalho, André Felipe,\n"
                            "Rodrigo Freitas e Amanda Lopes.", parent=self)

    def _menu_publico(self):
        return (("Entrar na conta", self.login_cliente), ("Criar conta", self.cadastro),
                ("Voltar ao início", self.inicio))

    def _formulario(self, area, titulo, descricao, campos, botao, enviar, link=None):
        moldura, card = self._cartao(area, (26, 19))
        moldura.pack(expand=True, padx=10)
        self._texto(card, titulo, "Cartao.Titulo").pack(anchor="w")
        self._texto(card, descricao, wraplength=450).pack(anchor="w", pady=(4, 12))
        entradas = []
        for rotulo, segredo in campos:
            self._texto(card, rotulo).pack(anchor="w", pady=(3, 3))
            entrada = ttk.Entry(card, width=39, show="•" if segredo else "")
            entrada.pack(fill="x", pady=(0, 3))
            entradas.append(entrada)
        erro = self._texto(card, "", "Erro", wraplength=440)
        erro.pack(anchor="w")

        def confirmar():
            try:
                enviar(*(entrada.get() for entrada in entradas))
            except (ValueError, OSError) as exc:
                erro.configure(text=str(exc))

        self._botao(card, botao, confirmar).pack(fill="x", pady=(5, 0))
        if link:
            self._botao(card, *link, estilo="Contorno").pack(pady=(8, 0))
        for entrada in entradas:
            entrada.bind("<Return>", lambda evento: confirmar())
        entradas[0].focus_set()

    def login_cliente(self):
        self.cliente = self.conta = None
        area = self._pagina("Portal do Cliente", self._menu_publico(), "Entrar na conta")
        self._formulario(area, "Entrar na conta", "Acesse o Portal do Cliente.",
                         (("CPF", False), ("Senha", True)), "Entrar", self._entrar_cliente,
                         ("Criar conta", self.cadastro))

    def _entrar_cliente(self, cpf, senha):
        cliente = self.ctrl.autenticar_cliente(re.sub(r"\D", "", cpf), senha)
        if cliente is None:
            raise ValueError("CPF ou senha inválidos.")
        self.cliente = cliente
        self.minha_conta()

    def cadastro(self, gerencia=False):
        if gerencia:
            area = self._pagina("Portal da Gerência", self._menu_gerencia(), "Clientes e contas")
        else:
            area = self._pagina("Portal do Cliente", self._menu_publico(), "Criar conta")

        def cadastrar(nome, cpf, telefone, email, senha, confirmacao):
            if senha != confirmacao:
                raise ValueError("As senhas não conferem.")
            cliente = Cliente(nome, cpf, telefone, email, senha)
            self.ctrl.cadastrar_cliente(cliente)
            if gerencia:
                self.gestao()
            else:
                self.cliente = cliente
                self.minha_conta()

        campos = (("Nome completo", False), ("CPF", False), ("Telefone com DDD", False),
                  ("E-mail", False), ("Senha", True), ("Confirme a senha", True))
        titulo = "Cadastrar cliente" if gerencia else "Criar conta"
        self._formulario(area, titulo, "Preencha seus dados para criar o cadastro.",
                         campos, "Enviar cadastro", cadastrar)

    def _menu_cliente(self):
        return (("Minha conta", self.minha_conta), ("Transações", self.transacoes),
                ("Extrato", self.extrato), ("Solicitações", self.solicitacao_cliente),
                ("Sair", self.login_cliente))

    def _selecionar_conta(self, area, contas, atualizar):
        linha = ttk.Frame(area, style="Fundo.TFrame")
        linha.pack(fill="x", pady=(0, 12))
        self._texto(linha, "Conta", "Fundo").pack(side="left", padx=(0, 9))
        seletor = ttk.Combobox(linha, values=[str(c.numeroConta) for c in contas],
                              state="readonly", width=16)
        assert self.conta is not None
        seletor.set(str(self.conta.numeroConta))
        seletor.pack(side="left")

        def selecionar(evento):
            self.conta = contas[seletor.current()]
            atualizar()

        seletor.bind("<<ComboboxSelected>>", selecionar)

    def _painel_cliente(self, titulo, descricao, atualizar):
        assert self.cliente is not None
        contas = self.ctrl.obter_contas_cliente(self.cliente)
        if self.conta not in contas:
            self.conta = contas[0] if contas else None
        area = self._pagina("Portal do Cliente", self._menu_cliente(), titulo)
        self._cabecalho(area, titulo, descricao)
        if contas:
            self._selecionar_conta(area, contas, atualizar)
        else:
            moldura, card = self._cartao(area)
            moldura.pack(fill="x")
            self._texto(card, "Você ainda não possui conta ativa.", "Cartao.Subtitulo").pack(anchor="w")
            self._botao(card, "Acompanhar ou solicitar abertura", self.solicitacao_cliente).pack(
                anchor="w", pady=(12, 0))
        return area

    def _tabela(self, area, colunas, altura=7):
        painel = ttk.Frame(area, style="Cartao.TFrame")
        painel.pack(fill="both", expand=True)
        tabela = ttk.Treeview(painel, columns=tuple(range(len(colunas))), show="headings",
                             height=altura, selectmode="browse")
        for i, (titulo, largura) in enumerate(colunas):
            tabela.heading(i, text=titulo, anchor="w")
            tabela.column(i, width=largura, minwidth=68)
        barra = ttk.Scrollbar(painel, orient="vertical", command=tabela.yview)
        tabela.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        tabela.pack(side="left", fill="both", expand=True)
        tabela.tag_configure("alternada", background="#F3F6FC")
        tabela.tag_configure("credito", foreground="#147344")
        tabela.tag_configure("debito", foreground="#A4262C")
        tabela.tag_configure("pendente", foreground="#80510A")
        return tabela

    def _historico(self, area, titulo, limite=None):
        moldura, card = self._cartao(area, 14)
        moldura.pack(fill="both", expand=True, pady=(12, 0))
        topo = ttk.Frame(card, style="Cartao.TFrame")
        topo.pack(fill="x", pady=(0, 7))
        self._texto(topo, titulo, "Cartao.Subtitulo").pack(side="left")
        if limite:
            self._botao(topo, "Ver extrato", self.extrato, "Contorno").pack(side="right")
        assert self.conta is not None
        movimentos = self.conta.historicoMovimentacoes
        if not movimentos:
            self._texto(card, "Nenhuma movimentação nesta conta.").pack(anchor="w")
            return
        tabela = self._tabela(card, (("Data e hora", 145), ("Operação", 225),
                                    ("Valor", 126), ("Saldo acumulado", 126)), limite or 9)
        saldo = Decimal("0.00")
        linhas = []
        for mov in movimentos:
            credito = getattr(mov, "direcao", "Crédito" if mov.tipo == "Depósito" else "Débito") == "Crédito"
            valor = Decimal(str(mov.valor))
            sinal = "+" if credito else "−"
            saldo += valor if credito else -valor
            linhas.append((mov.data_hora, mov.tipo, f"{sinal} {self._reais(valor)}", self._reais(saldo),
                           "credito" if credito else "debito"))
        for data, operacao, valor, total, cor in linhas[::-1][:limite]:
            tabela.insert("", "end", values=(data, operacao, valor, total), tags=(cor,))

    def minha_conta(self):
        assert self.cliente is not None
        area = self._painel_cliente("Minha conta", f"Olá, {self.cliente.nome}!", self.minha_conta)
        if self.conta is None:
            return
        saldo = ttk.Frame(area, padding=20, style="Saldo.TFrame")
        saldo.pack(fill="x")
        self._botao(saldo, "Nova transação", self.transacoes, "Contorno").pack(side="right")
        self._texto(saldo, "Saldo disponível", "Saldo").pack(anchor="w")
        self._texto(saldo, self._reais(self.conta.saldo), "Saldo.Titulo").pack(anchor="w")
        self._historico(area, "Atividades recentes", 4)

    def extrato(self):
        area = self._painel_cliente("Extrato", "Consulte as movimentações da conta.", self.extrato)
        if self.conta:
            self._texto(area, f"Saldo disponível  ·  {self._reais(self.conta.saldo)}",
                        "Fundo.Subtitulo").pack(anchor="w")
            self._historico(area, "Extrato completo")

    def transacoes(self):
        area = self._painel_cliente("Transações", "Realize depósitos, saques e transferências.",
                                    self.transacoes)
        conta = self.conta
        if conta is None:
            return
        moldura, card = self._cartao(area, 15)
        moldura.pack(fill="x")
        card.columnconfigure((0, 1), weight=1, uniform="campo")
        self._texto(card, "Tipo de transação").grid(row=0, column=0, sticky="w")
        self._texto(card, "Valor (R$)").grid(row=0, column=1, sticky="w", padx=(9, 0))
        tipo = ttk.Combobox(card, values=("Depósito", "Saque", "Transferência"), state="readonly")
        tipo.current(0)
        tipo.grid(row=1, column=0, sticky="ew", pady=4)
        valor = ttk.Entry(card)
        valor.grid(row=1, column=1, sticky="ew", padx=(9, 0), pady=4)
        rotulo_destino = self._texto(card, "Número da conta de destino")
        rotulo_destino.grid(row=2, column=0, sticky="w")
        destino = ttk.Entry(card)
        destino.grid(row=3, column=0, sticky="ew", pady=4)
        erro = self._texto(card, "", "Erro")
        erro.grid(row=4, column=0, columnspan=2, sticky="w")

        def atualizar_destino(evento=None):
            if tipo.get() == "Transferência":
                rotulo_destino.grid()
                destino.grid()
            else:
                rotulo_destino.grid_remove()
                destino.grid_remove()

        def confirmar():
            try:
                operacao = tipo.get()
                quantia = self._valor_monetario(valor.get())
                if operacao == "Transferência":
                    numero = destino.get().strip()
                    alvo = self.ctrl.obter_conta(int(numero)) if numero.isascii() and numero.isdigit() else None
                    if alvo is None:
                        raise ValueError("Conta de destino não encontrada.")
                    if not messagebox.askyesno("Confirmar transferência",
                                               f"Transferir {self._reais(quantia)} para {alvo.titular.nome} "
                                               f"(conta {alvo.numeroConta})?", parent=self):
                        return
                    self.ctrl.realizar_transferencia(conta, alvo, quantia)
                elif operacao == "Depósito":
                    self.ctrl.realizar_deposito(conta, quantia)
                else:
                    self.ctrl.realizar_saque(conta, quantia)
            except (ValueError, OSError) as exc:
                erro.configure(text=str(exc))
                return
            messagebox.showinfo("Transações", f"{operacao} concluído. Valor: {self._reais(quantia)}.", parent=self)
            self.transacoes()

        tipo.bind("<<ComboboxSelected>>", atualizar_destino)
        atualizar_destino()
        self._botao(card, "Continuar", confirmar).grid(row=5, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        self._historico(area, "Histórico de transações", 4)

    def _acao(self, operacao, atualizar):
        try:
            operacao()
        except (ValueError, OSError) as exc:
            messagebox.showerror("Banco 24 Horas", str(exc), parent=self)
            return
        atualizar()

    def solicitacao_cliente(self):
        area = self._pagina("Portal do Cliente", self._menu_cliente(), "Solicitações")
        self._cabecalho(area, "Solicitações", "Solicite a abertura de uma conta e acompanhe a análise.")
        moldura, card = self._cartao(area)
        moldura.pack(fill="x")
        cliente = self.cliente
        assert cliente is not None
        solicitacao = self.ctrl.acompanhar_solicitacao(cliente)
        if solicitacao:
            self._texto(card, f"Solicitação nº {solicitacao.id} · {solicitacao.status.title()}",
                        "Cartao.Subtitulo").pack(anchor="w")
            self._texto(card, f"Enviada em {solicitacao.dataSolicitacao:%d/%m/%Y às %H:%M}").pack(anchor="w")
            if solicitacao.motivoRejeicao:
                self._texto(card, solicitacao.motivoRejeicao, wraplength=460).pack(anchor="w")
            if solicitacao.status == Status.PENDENTE:
                return
        else:
            self._texto(card, "Nenhuma solicitação registrada.").pack(anchor="w")
        self._botao(card, "Solicitar abertura de conta", lambda: self._acao(
            lambda: self.ctrl.solicitar_abertura_conta(cliente), self.solicitacao_cliente
        )).pack(anchor="w", pady=(12, 0))

    def login_gerencia(self):
        area = self._pagina("Portal da Gerência", (("Voltar ao início", self.inicio),))

        def entrar(senha):
            if not Seguranca().senha_gerencia_valida(senha):
                raise ValueError("Senha administrativa incorreta.")
            self.painel_gerencia()

        self._formulario(area, "Acesso da gerência", "Entre com a senha administrativa do projeto.",
                         (("Senha", True),), "Entrar", entrar)

    def _menu_gerencia(self):
        return (("Visão geral", self.painel_gerencia), ("Solicitações", self.solicitacoes_gerencia),
                ("Clientes e contas", self.gestao), ("Sair", self.inicio))

    def _linhas_solicitacoes(self, tabela, solicitacoes):
        for item in solicitacoes:
            tabela.insert("", "end", iid=str(item.id), values=(
                f"#{item.id:05}", item.cliente.nome, f"{item.dataSolicitacao:%d/%m/%Y %H:%M}",
                item.status.title()), tags={Status.PENDENTE: ("pendente",),
                    Status.APROVADA: ("credito",), Status.REJEITADA: ("debito",)}.get(item.status, ()))

    def painel_gerencia(self):
        area = self._pagina("Portal da Gerência", self._menu_gerencia(), "Visão geral")
        self._cabecalho(area, "Painel da gerência", "Visão geral da agência, solicitações e contas.")
        pendentes = self.ctrl.listar_solicitacoes_pendentes()
        metricas = ttk.Frame(area, style="Fundo.TFrame")
        metricas.pack(fill="x")
        for i, (rotulo, total, acao) in enumerate((
            ("Solicitações pendentes", len(pendentes), self.solicitacoes_gerencia),
            ("Contas ativas", len(self.ctrl.banco.contas), self.gestao),
        )):
            metricas.columnconfigure(i, weight=1, uniform="metrica")
            moldura, card = self._cartao(metricas, 13)
            moldura.grid(row=0, column=i, sticky="nsew", padx=4)
            self._texto(card, rotulo).pack(anchor="w")
            self._texto(card, str(total), "Cartao.Titulo").pack(side="left")
            self._botao(card, "Abrir", acao, "Contorno").pack(side="right")
        moldura, card = self._cartao(area)
        moldura.pack(fill="both", expand=True, pady=(14, 0))
        self._texto(card, "Solicitações recentes", "Cartao.Subtitulo").pack(anchor="w", pady=(0, 10))
        tabela = self._tabela(card, (("Solicitação", 90), ("Solicitante", 175), ("Data", 132), ("Status", 86)))
        self._linhas_solicitacoes(tabela, list(reversed(self.ctrl.banco.solicitacoes.list()))[:7])
        if not self.ctrl.banco.solicitacoes.list():
            self._texto(card, "Nenhuma solicitação registrada.").pack(anchor="w", pady=(8, 0))

    def solicitacoes_gerencia(self):
        area = self._pagina("Portal da Gerência", self._menu_gerencia(), "Solicitações")
        self._cabecalho(area, "Solicitações de cadastro", "Analise as solicitações de abertura de conta.")
        pendentes = self.ctrl.listar_solicitacoes_pendentes()
        pedidos = {str(s.id): s for s in pendentes}
        esquerda, lista = self._cartao(area, 12)
        esquerda.pack(side="left", fill="both", expand=True, padx=(0, 8))
        direita, detalhes = self._cartao(area, 12)
        direita.pack(side="right", fill="both", expand=True)
        self._texto(lista, f"{len(pendentes)} solicitações pendentes", "Cartao.Subtitulo").pack(
            anchor="w", pady=(0, 9))
        tabela = self._tabela(lista, (("Solicitante", 152), ("Status", 78)))
        for item in pendentes:
            tabela.insert("", "end", iid=str(item.id), values=(item.cliente.nome, "Pendente"),
                          tags=("pendente",))

        def mostrar(evento=None):
            for filho in detalhes.winfo_children():
                filho.destroy()
            selecao = tabela.selection()
            if not selecao:
                self._texto(detalhes, "Selecione uma solicitação." if pendentes else
                            "Nenhuma solicitação pendente.", wraplength=205).pack(anchor="w")
                return
            pedido = pedidos[selecao[0]]
            self._texto(detalhes, f"Solicitação #{pedido.id:05}", "Cartao.Subtitulo").pack(anchor="w")
            for rotulo, texto in (("Nome completo", pedido.cliente.nome), ("CPF", pedido.cliente.cpf),
                                  ("E-mail", pedido.cliente.email), ("Telefone", pedido.cliente.telefone)):
                self._texto(detalhes, rotulo, font=("Arial", 9, "bold")).pack(anchor="w", pady=(10, 0))
                self._texto(detalhes, texto, wraplength=230).pack(anchor="w")

            def aprovar():
                if messagebox.askyesno("Confirmar aprovação", f"Abrir conta para {pedido.cliente.nome}?",
                                       parent=self):
                    self._acao(lambda: self.ctrl.aprovar_solicitacao(pedido), self.solicitacoes_gerencia)

            def recusar():
                motivo = simpledialog.askstring("Recusar solicitação", "Motivo (opcional)", parent=self)
                if motivo is not None:
                    self._acao(lambda: self.ctrl.rejeitar_solicitacao(pedido, motivo.strip() or
                               "(Não informado)"), self.solicitacoes_gerencia)

            acoes = ttk.Frame(detalhes, style="Cartao.TFrame")
            acoes.pack(anchor="w", pady=(15, 0))
            self._botao(acoes, "Aprovar", aprovar).pack(side="left", padx=(0, 5))
            self._botao(acoes, "Recusar", recusar, "Contorno").pack(side="left")

        tabela.bind("<<TreeviewSelect>>", mostrar)
        if pedidos:
            tabela.selection_set(next(iter(pedidos)))
        mostrar()

    def gestao(self):
        area = self._pagina("Portal da Gerência", self._menu_gerencia(), "Clientes e contas")
        self._cabecalho(area, "Gestão de contas", "Consulte e gerencie os clientes e suas contas.")
        moldura, card = self._cartao(area, 14)
        moldura.pack(fill="both", expand=True)
        busca = tk.StringVar(self)
        filtros = ttk.Frame(card, style="Cartao.TFrame")
        filtros.pack(fill="x", pady=(0, 12))
        self._texto(filtros, "Buscar por nome, CPF ou conta").pack(anchor="w")
        ttk.Entry(filtros, textvariable=busca).pack(side="left", fill="x", expand=True, padx=(0, 9))
        estado = ttk.Combobox(filtros, values=("Todos", "Com conta", "Sem conta"), state="readonly", width=13)
        estado.current(0)
        estado.pack(side="left")
        comandos = ttk.Frame(card, style="Cartao.TFrame")
        comandos.pack(side="bottom", fill="x", pady=(12, 0))
        tabela = self._tabela(card, (("Titular", 152), ("CPF", 105), ("Conta", 82),
                                    ("Saldo", 100), ("Status", 85)))
        linhas = {}

        def preencher(evento=None):
            tabela.delete(*tabela.get_children())
            linhas.clear()
            termo = busca.get().strip().casefold()
            for cliente in self.ctrl.banco.clientes.list():
                contas = self.ctrl.obter_contas_cliente(cliente)
                if estado.get() == "Com conta" and not contas:
                    continue
                if estado.get() == "Sem conta" and contas:
                    continue
                for conta in contas or [None]:
                    numero = str(conta.numeroConta) if conta else "—"
                    if termo not in f"{cliente.nome} {cliente.cpf} {numero}".casefold():
                        continue
                    item = tabela.insert("", "end", values=(cliente.nome, cliente.cpf, numero,
                                         self._reais(conta.saldo) if conta else "—", "Ativa" if conta else "Sem conta"),
                                         tags=("alternada",) if len(linhas) % 2 else ())
                    linhas[item] = (cliente, conta)
            habilitar()

        @staticmethod
        def selecionado():
            itens = tabela.selection()
            return linhas.get(itens[0]) if itens else None

        def detalhes():
            cliente, conta = selecionado()
            texto = f"{cliente.nome}\nCPF: {cliente.cpf}\nTelefone: {cliente.telefone}\nE-mail: {cliente.email}"
            if conta:
                texto += f"\n\nConta: {conta.numeroConta}\nSaldo: {self._reais(conta.saldo)}"
            messagebox.showinfo("Detalhes do cliente", texto, parent=self)

        def abrir():
            cliente, _ = selecionado()
            if messagebox.askyesno("Abrir conta", f"Abrir nova conta para {cliente.nome}?", parent=self):
                self._acao(lambda: self.ctrl.cadastrar_conta(cliente), preencher)

        def remover():
            cliente, _ = selecionado()
            if messagebox.askyesno("Remover cliente", f"Remover {cliente.nome} e todas as suas contas?",
                                   icon="warning", parent=self):
                self._acao(lambda: self.ctrl.remover_cliente(cliente.cpf), preencher)

        self._botao(comandos, "Cadastrar cliente", lambda: self.cadastro(gerencia=True)).pack(side="left")
        botoes = [self._botao(comandos, rotulo, acao, "Contorno") for rotulo, acao in (
            ("Ver detalhes", detalhes), ("Abrir conta", abrir), ("Remover cliente", remover)
        )]
        for botao in botoes:
            botao.pack(side="left", padx=(5, 0))

        def habilitar(evento=None):
            estado_botao = "normal" if selecionado() else "disabled"
            for botao in botoes:
                botao.configure(state=estado_botao)

        tabela.bind("<<TreeviewSelect>>", habilitar)
        tabela.bind("<Double-1>", lambda evento: detalhes() if selecionado() else None)
        busca.trace_add("write", lambda *_: preencher())
        estado.bind("<<ComboboxSelected>>", preencher)
        preencher()

    def executar(self):
        self.mainloop()

