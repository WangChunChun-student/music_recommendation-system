from typing import List, Optional, Dict, Any

from app.core.vector_store import VectorStore
from app.core.config import settings
from qdrant_client import models


class VectorRepository:

    def __init__(self):
        vector_store = VectorStore()
        self.vector_client = vector_store.client

    async def search_vector_by_user_id(self, user_id: str) -> Optional[List[float]]:
        """
        根據 user_id 搜尋對應的使用者向量。

        Args:
            user_id: 使用者 ID。

        Returns:
            如果找到，則回傳使用者向量（List[float]）；
            否則回傳 None。
        """
        try:
            # 使用 scroll API 搜尋
            records, _ = self.vector_client.scroll(
                collection_name=settings.COLLECTION_NAME_USER_HISTORY,
                scroll_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="original_id",
                            match=models.MatchValue(
                                value=user_id,
                            ),
                        )
                    ],
                ),
                limit=1,
                with_vectors=True
            )

            # 如果找不到任何紀錄，表示該使用者沒有向量
            if not records:
                print(f"找不到 user_id '{user_id}' 的向量。")
                return None

            # 提取向量並處理相容性
            user_vector = records[0].vector
            
            # 若為字典形式（Named Vector），取出第一個向量陣列
            if isinstance(user_vector, dict):
                user_vector = list(user_vector.values())[0]

            return user_vector

        except Exception as e:
            print(f"搜尋 user_id '{user_id}' 的向量時發生錯誤: {e}")
            raise

    async def search_similar_users(
        self,
        query_vector: List[float],
        limit: int
    ):
        """
        根據輸入的查詢向量（query_vector）在向量資料庫中搜尋相似的使用者。
        """
        try:
            # 新版 qdrant-client 使用 query_points
            response = self.vector_client.query_points(
                collection_name=settings.COLLECTION_NAME_USER_HISTORY,
                query=query_vector,
                limit=limit,
                with_payload=True
            )

            # 回傳 points 列表
            return response.points

        except Exception as e:
            print(f"搜尋相似用戶的向量時發生錯誤: {e}")
            raise

    async def cleanup(self):
        # 注意：同步版 QdrantClient 的 close 不需要 await，若使用 AsyncQdrantClient 才需要
        if hasattr(self.vector_client, "close"):
            self.vector_client.close()