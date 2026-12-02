from django.db import models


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

    class Meta:
        # Ordena a listagem dos veículos do mais recente para o mais antigo
        ordering = ["-criado_em"]
        verbose_name = "Carro"
        verbose_name_plural = "Carros"

    def __str__(self):
        # Exibição legível do objeto no Django Admin e nos logs
        return f"{self.marca} {self.modelo} ({self.placa})"