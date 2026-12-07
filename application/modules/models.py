from ..extensions import db


class Module(db.Model):
    __tablename__ = "modules"

    id = db.Column(db.Integer, primary_key=True)
    system_name = db.Column(db.String(80), unique=True, nullable=False)
    display_name = db.Column(db.String(150), nullable=False)
    active = db.Column(db.Boolean, nullable=False, default=True)
    for_admin_only = db.Column(db.Boolean, nullable=False, default=False)
    type = db.Column(db.String(20), nullable=False)
    blueprint = db.Column(db.String(100))
    url = db.Column(db.String(2048))
    order = db.Column(db.Integer, nullable=False, default=0)
