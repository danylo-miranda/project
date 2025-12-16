from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from datetime import timedelta

# Usuário (customizado para controle de plano)
class User(AbstractUser):
    PLANO_CHOICES = (
        ("basic", "Básico"),
        ("premium", "Premium"),
    )

    plano = models.CharField(
        max_length=20,
        choices=PLANO_CHOICES,
        default="basic"
    )

    limite_gb_mes = models.IntegerField(default=10)
    consumo_gb_mes = models.FloatField(default=0)

    ultimo_download = models.DateTimeField(null=True, blank=True)

    def em_cooldown(self, horas=24):
        if not self.ultimo_download:
            return False
        return timezone.now() < self.ultimo_download + timedelta(hours=horas)

    def __str__(self):
        return self.email or self.username

# Jogos (metadados apenas)
class Game(models.Model):
    slug = models.SlugField(unique=True)
    nome = models.CharField(max_length=255)

    arquivo = models.CharField(
        max_length=255,
        help_text="Nome do arquivo no HD"
    )

    caminho_fisico = models.CharField(
        max_length=500,
        default="/data/downloads/"
    )

    tamanho_bytes = models.BigIntegerField()
    ativo = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def tamanho_gb(self):
        return round(self.tamanho_bytes / (1024 ** 3), 2)

    def __str__(self):
        return self.nome


# Log de downloads (auditoria mínima)
class DownloadLog(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    game = models.ForeignKey(
        Game,
        on_delete=models.CASCADE
    )

    tamanho_bytes = models.BigIntegerField()
    ip = models.GenericIPAddressField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.game}"

