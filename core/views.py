from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from .models import Game, DownloadLog


@login_required
def download_game(request, slug):
    game = get_object_or_404(Game, slug=slug, ativo=True)
    user = request.user

    # --- Regras de negócio ---
    tamanho_gb = game.tamanho_gb()

    # Limite mensal
    if user.consumo_gb_mes + tamanho_gb > user.limite_gb_mes:
        return HttpResponseForbidden("Limite mensal excedido.")

    # Cooldown (24h padrão)
    if user.em_cooldown():
        return HttpResponseForbidden("Aguarde para realizar um novo download.")

    # --- Autorizado: delega o arquivo ao Nginx ---
    response = HttpResponse()
    response["X-Accel-Redirect"] = f"/protected/{game.arquivo}"
    response["Content-Disposition"] = f'attachment; filename="{game.arquivo}"'
    response["Content-Type"] = "application/octet-stream"

    # --- Auditoria ---
    DownloadLog.objects.create(
        user=user,
        game=game,
        tamanho_bytes=game.tamanho_bytes,
        ip=request.META.get("REMOTE_ADDR", "")
    )

    user.consumo_gb_mes += tamanho_gb
    user.ultimo_download = timezone.now()
    user.save(update_fields=["consumo_gb_mes", "ultimo_download"])

    return response
