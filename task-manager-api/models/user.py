import hashlib
import hmac

from werkzeug.security import check_password_hash, generate_password_hash

from database import db
from utils.helpers import utcnow


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default='user')
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    def to_dict(self):
        # O hash da senha nunca sai da API.
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'active': self.active,
            'created_at': str(self.created_at),
        }

    def set_password(self, pwd):
        self.password = generate_password_hash(pwd)

    def _is_legacy_md5(self):
        return len(self.password or '') == 32 and '$' not in self.password

    def check_password(self, pwd):
        if self._is_legacy_md5():
            ok = hmac.compare_digest(self.password, hashlib.md5(pwd.encode()).hexdigest())
            if ok:
                self.set_password(pwd)  # migra o hash legado no primeiro login válido
            return ok
        return check_password_hash(self.password, pwd)

    def is_admin(self):
        return self.role == 'admin'
