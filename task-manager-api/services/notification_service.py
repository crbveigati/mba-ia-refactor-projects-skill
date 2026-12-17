"""Notificações por e-mail, com SMTP injetado pela configuração."""
import logging
import smtplib

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, host="", port=587, user="", password="", smtp_factory=smtplib.SMTP):
        self._host, self._port = host, port
        self._user, self._password = user, password
        self._smtp_factory = smtp_factory

    def send_email(self, to, subject, body):
        if not self._host:
            logger.info("SMTP não configurado; e-mail para %s registrado só em log: %s", to, subject)
            return False
        try:
            with self._smtp_factory(self._host, self._port, timeout=10) as server:
                server.starttls()
                server.login(self._user, self._password)
                server.sendmail(self._user, to, f"Subject: {subject}\n\n{body}")
            logger.info("E-mail enviado para %s", to)
            return True
        except (smtplib.SMTPException, OSError) as exc:
            logger.warning("Falha ao enviar e-mail para %s: %s", to, exc)
            return False

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = (f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\n"
                f"Prioridade: {task.priority}\nStatus: {task.status}")
        return self.send_email(user.email, subject, body)
