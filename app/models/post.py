from datetime import datetime
from sqlalchemy import String,Text,ForeignKey,DateTime,func
from sqlalchemy.orm import Mapped,mapped_column,relationship

from app.db.base import Base


class Post(Base):
    __tablename__ = "posts"
    
    id: Mapped[int] =mapped_column(primary_key=True)
    
    author_id :Mapped[int] = mapped_column(ForeignKey("users.id",ondelete ="CASCADE"),index =True)
    
    title : Mapped[str] = mapped_column(String(200))
    
    content : Mapped[str] = mapped_column(Text)
    
    image_url :Mapped[str | None] = mapped_column(String(500),nullable=True)
    
    created_at :Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now())
    
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True),onupdate=func.now(),nullable=True)
    
    author: Mapped["User"] = relationship(
    back_populates="posts")

    comments: Mapped[list["Comment"]] = relationship(
        back_populates="post",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
     
    likes: Mapped[list["Like"]] = relationship(
        back_populates="post",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    post_tags: Mapped[list["PostTag"]] = relationship(
        back_populates="post",
        cascade="all, delete-orphan",
        passive_deletes=True
    )