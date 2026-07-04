"""Notificações do pedido — isoladas do controller, via logger estruturado (sem print)."""

import logging

log = logging.getLogger("loja.notificacao")


def pedido_criado(pedido_id, usuario_id):
    log.info(
        "pedido_criado id=%s usuario=%s (email/sms/push disparados)",
        pedido_id,
        usuario_id,
    )


def status_alterado(pedido_id, status):
    log.info("status_alterado pedido=%s status=%s", pedido_id, status)
