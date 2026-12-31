from typing import List, Dict, Any, Optional
from sqlmodel import Session
from app.crud.crud_vector import VectorRepository
from app.crud.crud_user import get_users as crud_get_users, get_user_history
from app.services.song_service import SongService


class UserVectorService:
    """
    處理用戶向量相關的業務邏輯，包括推薦歌曲。
    """

    def __init__(self, db: Session):
        self.vector_repository = VectorRepository()
        self.db = db

    async def get_recommended_songs(
        self, user_id: str, limit: int
    ) -> List[Dict[str, Any]]:
        """
        根據用戶 ID 獲取推薦歌曲列表。
        :param user_id: 要獲取推薦的用戶 ID。
        :param limit: 推薦歌曲的數量限制。
        :return: 推薦歌曲的詳細資訊列表。
        """
        try:
            # 1. 查詢用戶向量
            user_vector = await self.vector_repository.search_vector_by_user_id(user_id)
            if not user_vector:
                raise ValueError(
                    f"No vector found for user ID: {user_id}. Cannot generate recommendations."
                )

            # 2. 搜尋相似用戶（將搜尋數量放大至 max(limit * 5, 50)，大幅降低推薦清單為空的機率）
            similar_users = await self._find_similar_users(
                user_id=user_id,
                user_vector=user_vector,
                limit=limit + 1
            )

            # 3. 從相似用戶的聽歌紀錄中，排除用戶已聽過的，作為推薦清單
            recommended_song_ids = await self._get_recommendations_from_similar_users(
                user_id=user_id,
                similar_user_ids=similar_users
            )

            # 根據 limit 參數截取推薦歌曲 ID
            recommended_song_ids = recommended_song_ids[:limit]

            # 4. 獲取推薦歌曲的詳細資訊
            recommended_songs_details = []
            for song_id in recommended_song_ids:
                song_details = self._fetch_song_details(song_id)
                if song_details:  # 確保歌曲詳情存在
                    # 修正 Bug 1: song_details 本身就是 dict，直接 append
                    recommended_songs_details.append(song_details)

            return recommended_songs_details

        except ValueError as e:
            raise e
        except Exception as e:
            print(f"Error in get_recommended_songs: {e}")
            raise e

    async def _find_similar_users(
        self, user_id: str, user_vector: List[float], limit: int
    ) -> List[str]:
        """
        內部方法：在 Qdrant 中搜尋與給定向量相似的用戶。
        """
        search_result = await self.vector_repository.search_similar_users(
            user_vector, limit
        )

        # 從 Point 中提取 original_id (用戶 ID) 並排除自己
        similar_users = [
            point.payload['original_id']
            for point in search_result
            if point.payload
            and 'original_id' in point.payload
            and point.payload['original_id'] != user_id
        ]

        if not similar_users:
            return []  # 沒有找到相似用戶，或只有自己

        return similar_users

    async def _get_recommendations_from_similar_users(
        self, user_id: str, similar_user_ids: List[str]
    ) -> List[str]:
        """
        內部方法：從相似用戶的歷史記錄中篩選推薦歌曲。
        """
        # 從 PostgreSQL 獲取當前用戶的歷史記錄
        user_history_songs = set(get_user_history(self.db, user_id))
        recommended_songs = set()

        for similar_user_id in similar_user_ids:
            # 從 PostgreSQL 獲取相似用戶的歷史記錄
            similar_user_history_songs = set(
                get_user_history(self.db, similar_user_id)
            )
            # 找到相似用戶聽過但當前用戶未聽過的歌曲
            new_recommendations = (
                similar_user_history_songs - user_history_songs
            )
            recommended_songs.update(new_recommendations)

        return list(recommended_songs)  # 返回唯一歌曲 ID 列表

    def _fetch_song_details(self, song_id: str) -> Optional[Dict[str, Any]]:
        """
        內部方法：從 PostgreSQL 獲取歌曲的詳細資訊。
        """
        song_service = SongService(self.db)
        song_details = song_service.get_song(song_id)

        if not song_details:
            print(f"Warning: Song with ID {song_id} not found in DB.")
            return None

        return song_details

    async def get_users(self, skip: int = 0, limit: int = 10) -> List[str]:
        """
        獲取所有用戶的列表。
        :param limit: 返回的用戶數量限制。
        :return: 用戶 ID 列表。
        """
        if limit <= 0:
            raise ValueError("Limit must be a positive integer.")

        try:
            return crud_get_users(self.db, skip=skip, limit=limit)
        except Exception as e:
            raise RuntimeError(f"An error occurred while fetching users: {e}")