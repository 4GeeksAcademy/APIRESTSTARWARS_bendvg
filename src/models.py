from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

db = SQLAlchemy()

class User(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(nullable=False)
    
    fav_planets: Mapped[list["Fav_planet"]] = relationship(back_populates="user")
    fav_chars: Mapped[list["Fav_char"]] = relationship(back_populates="user")

    @classmethod
    def get_all_users(cls):
        return db.session.scalars(db.select(cls)).all()

    def serialize(self):
        return {
            "id": self.id,
            "username": self.username,
        }

class Planets(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    population: Mapped[int] = mapped_column(nullable=False)
    
    characters: Mapped[list["Characters"]] = relationship(back_populates="planet")
    fav_planets: Mapped[list["Fav_planet"]] = relationship(back_populates="planet")

    @classmethod
    def get_all_planets(cls):
        return db.session.scalars(db.select(cls)).all()

    @classmethod
    def get_a_planet(cls, id):
        return db.session.get(cls, id)

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "population": self.population,
        }

class Characters(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(120), nullable=False)
    last_name: Mapped[str] = mapped_column(String(120), nullable=False)
    gender: Mapped[str] = mapped_column(String(120), nullable=False)
    specie: Mapped[str] = mapped_column(String(120), nullable=False)
    planet_id: Mapped[int] = mapped_column(ForeignKey("planets.id"))
    
    planet: Mapped["Planets"] = relationship(back_populates="characters")
    fav_chars: Mapped[list["Fav_char"]] = relationship(back_populates="characters")

    @classmethod
    def get_all_characters(cls):
        return db.session.scalars(db.select(cls)).all()

    @classmethod
    def get_a_char(cls, id):
        return db.session.get(cls, id)

    def serialize(self):
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "gender": self.gender,
            "specie": self.specie,
            "planet_id": self.planet_id
        }

class Fav_planet(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    planet_id: Mapped[int] = mapped_column(ForeignKey("planets.id"))
    
    user: Mapped["User"] = relationship(back_populates="fav_planets")
    planet: Mapped["Planets"] = relationship(back_populates="fav_planets")

    @classmethod
    def get_by_user(cls, user_id):
        return db.session.scalars(db.select(cls).filter_by(user_id=user_id)).all()

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "planet_id": self.planet_id,
            "planet_name": self.planet.name if self.planet else None
        }

class Fav_char(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    char_id: Mapped[int] = mapped_column(ForeignKey("characters.id"))
    
    user: Mapped["User"] = relationship(back_populates="fav_chars")
    characters: Mapped["Characters"] = relationship(back_populates="fav_chars")

    @classmethod
    def get_by_user(cls, user_id):
        return db.session.scalars(db.select(cls).filter_by(user_id=user_id)).all()

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "char_id": self.char_id,
            "character_name": self.characters.first_name if self.characters else None
        }