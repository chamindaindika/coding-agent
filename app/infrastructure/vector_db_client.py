from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import uuid
import logging
from qdrant_client import AsyncQdrantClient
from qdrant_client.models import (
    PointStruct,
    Distance,
    VectorParams,
    Filter,
)

logger = logging.getLogger(__name__)

@dataclass
class VectorRecord:
    id: str
    vector: List[float]
    payload: Optional[Dict[str, Any]] = None

class VectorDbClient:

    def __init__(
        self,
        host: str = "localhost",
        port: int = 6333,
        collection_name: str = "default",
        vector_size: Optional[int] = None,
        distance: Distance = Distance.COSINE,
    ):
        self.host = host
        self.port = port
        self.collection_name = collection_name
        self.vector_size = vector_size
        self.distance = distance

        self.client = AsyncQdrantClient(host=self.host, port=self.port)

    async def health_check(self) -> bool:
        try:
            self.client.get_collections()
            return True
        except Exception as e:
            logger.error(f"Qdrant health check failed: {e}")
            return False

    async def create_collection(self, vector_size: Optional[int] = None):
        size = vector_size or self.vector_size
        if size is None:
            raise ValueError("vector_size must be provided")

        if not self.collection_exists():
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=size,
                    distance=self.distance,
                ),
            )
            logger.info(f"Collection '{self.collection_name}' created")

    async def recreate_collection(self, vector_size: Optional[int] = None):
        size = vector_size or self.vector_size
        if size is None:
            raise ValueError("vector_size must be provided")

        self.client.recreate_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(
                size=size,
                distance=self.distance,
            ),
        )

    async def collection_exists(self) -> bool:
        collections = self.client.get_collections().collections
        return any(c.name == self.collection_name for c in collections)

    async def delete_collection(self):
        self.client.delete_collection(self.collection_name)

    async def list_collections(self) -> List[str]:
        return [c.name for c in self.client.get_collections().collections]

    # ----------------------------------------
    # Insert / Upsert
    # ----------------------------------------
    async def upsert(
        self,
        vectors: List[List[float]],
        payloads: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None,
    ) -> List[str]:

        if ids is None:
            ids = [str(uuid.uuid4()) for _ in vectors]

        points = []
        for i, vector in enumerate(vectors):
            payload = payloads[i] if payloads else {}

            points.append(
                PointStruct(
                    id=ids[i],
                    vector=vector,
                    payload=payload,
                )
            )

        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
        )

        return ids

    # ----------------------------------------
    # Search
    # ----------------------------------------
    async def search(
        self,
        query_vector: List[float],
        top_k: int = 5,
        filters: Optional[Filter] = None,
    ) -> List[Dict[str, Any]]:

        results = await self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=top_k,
            query_filter=filters,
        )

        return [
            {
                "id": r.id,
                "score": r.score,
                "payload": r.payload,
            }
            for r in results.points
        ]

    # ----------------------------------------
    # Delete
    # ----------------------------------------
    async def delete(self, ids: List[str]):
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=ids,
        )

    async def delete_by_filter(self, filters: Filter):
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=filters,
        )

    # ----------------------------------------
    # Fetch
    # ----------------------------------------
    async def get(self, ids: List[str]) -> List[Dict[str, Any]]:
        records = self.client.retrieve(
            collection_name=self.collection_name,
            ids=ids,
        )
        return [r.dict() for r in records]

    # ----------------------------------------
    # Count
    # ----------------------------------------
    async def count(self, filters: Optional[Filter] = None) -> int:
        result = self.client.count(
            collection_name=self.collection_name,
            count_filter=filters,
        )
        return result.count

    # ----------------------------------------
    # Scroll (Pagination)
    # ----------------------------------------
    async def scroll(
        self,
        limit: int = 10,
        offset: Optional[str] = None,
        filters: Optional[Filter] = None,
    ):
        return self.client.scroll(
            collection_name=self.collection_name,
            limit=limit,
            offset=offset,
            scroll_filter=filters,
        )




#     async def search(self, text: str) -> List[float]:
#         response = await self.client.embeddings.create(
#             model="text-embedding-3-small",
#             input=text
#         )
#
#         return response.data[0].embedding
#
#     async def store(self, embedding: str):
#         response = await self.client.chat.completions.create(
#             model="gpt-4.1",
#             messages=[
#                 {"role": "system", "content": system},
#                 {"role": "user", "content": user}
#             ],
#             temperature=0.2
#         )
#
#         return response.choices[0].message.content