from elasticsearch import AsyncElasticsearch
from .config import settings

_es: AsyncElasticsearch | None = None

PRODUCTS_INDEX = f"{settings.elasticsearch_index_prefix}_products"


async def get_es() -> AsyncElasticsearch:
    global _es
    if _es is None:
        _es = AsyncElasticsearch([settings.elasticsearch_url])
    return _es


async def close_es():
    global _es
    if _es:
        await _es.close()
        _es = None


async def ensure_index():
    es = await get_es()
    if not await es.indices.exists(index=PRODUCTS_INDEX):
        await es.indices.create(
            index=PRODUCTS_INDEX,
            body={
                "mappings": {
                    "properties": {
                        "id": {"type": "keyword"},
                        "title": {"type": "text", "analyzer": "english"},
                        "store": {"type": "keyword"},
                        "price": {"type": "float"},
                        "rating": {"type": "float"},
                        "review_count": {"type": "integer"},
                        "url": {"type": "keyword"},
                        "embedding": {
                            "type": "dense_vector",
                            "dims": 1536,
                            "index": True,
                            "similarity": "cosine",
                        },
                        "created_at": {"type": "date"},
                    }
                }
            },
        )
