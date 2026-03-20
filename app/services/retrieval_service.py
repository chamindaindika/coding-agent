import json
from typing import Any, List
from app.schemas.analysis_schema import AnalysisResponse
from openai import AsyncOpenAI
from qdrant_client import QdrantClient

class RetrievalService:

    def __init__(self):
        self.llm_client = AsyncOpenAI()

        self.qdrant = QdrantClient(
            host="qdrant",  # docker service name or host
            port=6333
        )

        self.collection_name = "code_embeddings"

    async def expand_query(self, query: str) -> List[str]:
        prompt = f"""
Generate 5 variations of this query for code search.

Query:
{query}

Return as JSON array.
"""

        response = await self.llm.chat.completions.create(
            model="gpt-4.1",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            response_format={"type": "json_object"}
        )

        data = response.choices[0].message.content
        queries = eval(data) if isinstance(data, str) else data

        return queries

    async def embed(self, text: str) -> List[float]:
        res = await self.llm.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        return res.data[0].embedding

    def vector_search(self, embedding: List[float], limit=5):

        return self.qdrant.search(
            collection_name=self.collection_name,
            query_vector=embedding,
            limit=limit
        )

    def keyword_search(self, query: str, limit=5):

        return self.qdrant.search(
            collection_name=self.collection_name,
            query_vector=None,
            query_filter={
                "must": [
                    {
                        "key": "content",
                        "match": {"text": query}
                    }
                ]
            },
            limit=limit
        )

    def merge_results(self, results: List[Any]) -> List[Dict]:

        seen = set()
        merged = []

        for res in results:
            for hit in res:
                key = hit.id
                if key not in seen:
                    seen.add(key)
                    merged.append({
                        "id": hit.id,
                        "content": hit.payload.get("content", "")
                    })

        return merged

    async def rerank(self, query: str, documents: List[Dict]) -> List[Dict]:

        docs_text = "\n\n".join([
            f"{i}. {doc['content'][:500]}"
            for i, doc in enumerate(documents)
        ])

        prompt = f"""
Rank the following documents based on relevance to the query.

Query:
{query}

Documents:
{docs_text}

Return JSON array of indices sorted by relevance.
"""

        response = await self.llm.chat.completions.create(
            model="gpt-4.1",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            response_format={"type": "json_object"}
        )

        order = eval(response.choices[0].message.content)

        return [documents[i] for i in order]

    async def retrieve(self, query: str) -> List[str]:

        # 1. Expand query
        expanded_queries = await self.expand_query(query)

        all_results = []

        # 2. Search for each query
        for q in expanded_queries:

            embedding = await self.embed(q)

            vector_res = self.vector_search(embedding)
            keyword_res = self.keyword_search(q)

            all_results.append(vector_res)
            all_results.append(keyword_res)

        # 3. Merge
        merged = self.merge_results(all_results)

        # 4. Rerank
        reranked = await self.rerank(query, merged)

        # 5. Return top contexts
        return [doc["content"] for doc in reranked[:5]]