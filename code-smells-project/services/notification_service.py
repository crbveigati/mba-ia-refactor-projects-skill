"""Notificações de pedidos. Hoje só registra em log (integração real fica plugável)."""
import logging


class NotificationService:
    def __init__(self, logger=None):
        self._log = logger or logging.getLogger("notificacoes")

    def pedido_criado(self, pedido_id, usuario_id):
        self._log.info("Notificação (email/sms/push): pedido %s criado para usuário %s", pedido_id, usuario_id)

    def status_alterado(self, pedido_id, status):
        if status == "aprovado":
            self._log.info("Notificação: pedido %s aprovado, preparar envio", pedido_id)
        elif status == "cancelado":
            self._log.info("Notificação: pedido %s cancelado, devolver estoque", pedido_id)
