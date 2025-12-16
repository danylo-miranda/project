from django.contrib import admin
from .models import Game, DownloadLog, User


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ("nome", "slug", "ativo", "created_at")
    prepopulated_fields = {"slug": ("nome",)}


@admin.register(DownloadLog)
class DownloadLogAdmin(admin.ModelAdmin):
    list_display = ("user", "game", "created_at", "ip")
    readonly_fields = ("user", "game", "tamanho_bytes", "created_at", "ip")


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("username", "plano", "limite_gb_mes", "consumo_gb_mes")
