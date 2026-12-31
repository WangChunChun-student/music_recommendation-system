from typing import Optional, List

from sqlmodel import (
    SQLModel,
    Field,
    Relationship,
    create_engine,
    Session
    )

import psycopg2


# 定義 Artist 資料表模型
class Artist(SQLModel, table=True):

    __tablename__ = "artists"

    artist_id: str = Field(primary_key=True)
    artist_name: str
    artist_hotness: float

    # 建立與 Song 的關聯：一個 Artist 可以有多首 Songs
    # back_populates 用於在另一個模型中建立反向關聯
    songs: List["Song"] = Relationship(back_populates="artist")


# 定義 Song 資料表模型
class Song(SQLModel, table=True):

    __tablename__ = 'songs'

    song_id: str = Field(primary_key=True)
    song_title: str = Field(index=True)  # 為 song_title 建立索引

    # artist_id 作為外鍵，參考 artists 資料表的主鍵 artist_id
    artist_id: str = Field(foreign_key="artists.artist_id")

    song_hotness: Optional[float] = Field(default=None)
    year: Optional[int] = Field(default=None)

    # 建立與 Artist 的關聯：一首 Song 屬於一個 Artist
    artist: Optional["Artist"] = Relationship(
        back_populates="songs"
    )

    # 建立與 AudioFeatures 的一對一關聯
    # uselist=False 表示這是一對一關係，每個 Song 最多只有一個 AudioFeatures
    audio_features: Optional["AudioFeatures"] = Relationship(
        back_populates="song",
        sa_relationship_kwargs={"uselist": False}
    )



# 定義 AudioFeatures 資料表模型
class AudioFeatures(SQLModel, table=True):

    __tablename__ = "audio_features"

    # song_id 同時作為主鍵和外鍵，連結到 Song 資料表的 song_id
    song_id: str = Field(
        foreign_key="songs.song_id",
        primary_key=True
    )

    danceability: float
    energy: float
    key: int
    loudness: float
    tempo: float

    # 建立與 Song 的關聯：一個 AudioFeatures 屬於一首 Song
    song: Optional["Song"] = Relationship(
        back_populates="audio_features"
    )


engine = create_engine("postgresql+psycopg2://username:password@localhost:5432/music_database")

# 用於建立所有資料表
def create_table(engine):
    SQLModel.metadata.create_all(engine)

# 用於刪除所有資料表
def drop_table(engine):
    SQLModel.metadata.drop_all(engine)

# 用於建立資料庫會話
def create_session(engine):
    with Session(engine) as session:
        return session



class UserSongPlay(SQLModel, table=True):

    __tablename__ = 'user_song_play'

    id: int = Field(default=None, primary_key=True)
    user_id: str = Field(max_length=40, nullable=False)
    song_id: str = Field(max_length=18, nullable=False)
    play_count: int





