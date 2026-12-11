from django.db import models


class Filial(models.Model):
    nome = models.CharField(max_length=100)
    cidade = models.CharField(max_length=80)
    endereco = models.CharField(max_length=200)
    telefone = models.CharField(max_length=15)

    class Meta:
        ordering = ["cidade", "nome"]
        verbose_name = "Filial"
        verbose_name_plural = "Filiais"
        constraints = [
            models.UniqueConstraint(
                fields=["nome", "cidade"],
                name="unique_filial_nome_cidade",
            )
        ]

    def __str__(self):
        return f"{self.nome} - {self.cidade}"


class Cliente(models.Model):
    nome = models.CharField(max_length=120)
    cpf = models.CharField(max_length=11, unique=True)
    cnh = models.CharField(max_length=11, unique=True)
    telefone = models.CharField(max_length=15)

    class Meta:
        ordering = ["nome"]
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"

    def __str__(self):
        return f"{self.nome} (CPF: {self.cpf})"


class Carro(models.Model):
    # Opções permitidas para a categoria do veículo no banco e no painel admin
    CATEGORIA_CHOICES = [
        ("economico", "Econômico"),
        ("sedan", "Sedan"),
        ("suv", "SUV"),
    ]

    # Campos principais do veículo conforme especificação do Grupo 21
    modelo = models.CharField(max_length=100)
    marca = models.CharField(max_length=100)
    placa = models.CharField(max_length=10, unique=True)  # Impede cadastro de placas duplicadas
    ano = models.IntegerField()
    valor_diaria = models.DecimalField(max_digits=8, decimal_places=2)
    categoria = models.CharField(
        max_length=20,
        choices=CATEGORIA_CHOICES,
        default="economico",
    )
    disponivel = models.BooleanField(default=True)  # Define se o carro está livre na frota
    criado_em = models.DateTimeField(auto_now_add=True)  # Registra automaticamente data e hora de criação
    filial = models.ForeignKey(
        Filial,
        on_delete=models.PROTECT,
        related_name="carros",
        null=True,
        blank=True,
    )

    class Meta:
        # Ordena a listagem dos veículos do mais recente para o mais antigo
        ordering = ["-criado_em"]
        verbose_name = "Carro"
        verbose_name_plural = "Carros"

    def __str__(self):
        # Exibição legível do objeto no Django Admin e nos logs
        return f"{self.marca} {self.modelo} ({self.placa})"


class Aluguel(models.Model):
    STATUS_CHOICES = [
        ("ativo", "Ativo"),
        ("finalizado", "Finalizado"),
        ("cancelado", "Cancelado"),
    ]

    data_retirada = models.DateTimeField()
    data_prevista_devolucao = models.DateTimeField()
    data_devolucao = models.DateTimeField(null=True, blank=True)
    valor_total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="ativo",
    )
    carro = models.ForeignKey(
        Carro,
        on_delete=models.PROTECT,
        related_name="alugueis",
    )
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name="alugueis",
    )

    class Meta:
        ordering = ["-data_retirada"]
        verbose_name = "Aluguel"
        verbose_name_plural = "Aluguéis"

    def __str__(self):
        return f"Aluguel #{self.id} - {self.carro.placa} ({self.cliente.nome})"