import asyncio
from qdrant_client import QdrantClient
from app.core.config import settings

client = QdrantClient(host="localhost", port=6333)

# 隨機滾動取出前 5 筆紀錄
records, _ = client.scroll(
    collection_name=settings.COLLECTION_NAME_USER_HISTORY,
    limit=5,
    with_payload=True
)

print("--- 資料庫中現有的 User ID 列表 ---")
for r in records:
    # 印出 payload 看真正的 key 名稱與 ID 值
    print(r.payload)