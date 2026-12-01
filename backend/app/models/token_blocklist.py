from sqlalchemy import Column, DateTime, Integer, String, func

from app.models.base import Base


class TokenBlockList(Base):
    __tablename__ = "token_blocklist"

    id = Column(Integer, primary_key=True, autoincrement=True)
    jti = Column(String, nullable=False, index=True)
    created_at = Column(DateTime, default=func.now())
