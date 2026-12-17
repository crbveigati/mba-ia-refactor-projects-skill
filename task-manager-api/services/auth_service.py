"""Emissão e verificação de token assinado (substitui o 'fake-jwt-token-<id>')."""
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer


class AuthService:
    def __init__(self, secret_key, max_age_seconds):
        self._serializer = URLSafeTimedSerializer(secret_key, salt="task-manager-auth")
        self._max_age = max_age_seconds

    def issue_token(self, user):
        return self._serializer.dumps({"user_id": user.id, "role": user.role})

    def verify_token(self, token):
        try:
            return self._serializer.loads(token, max_age=self._max_age)
        except (BadSignature, SignatureExpired):
            return None
