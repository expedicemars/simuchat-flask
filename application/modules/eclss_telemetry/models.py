from ...extensions import db


class EclssEvent(db.Model):
    __tablename__ = "eclss_events"

    id = db.Column(db.Integer, primary_key=True)
    time = db.Column(db.Float, nullable=False, index=True) # seconds since start of simulation
    category = db.Column(db.String(50), nullable=False)  # scheduled, command, manual
    change = db.Column(db.JSON, nullable=False) # který parametr se mění a jak
    command = db.Column(db.String(255)) # původní příkaz zadaný posádkou