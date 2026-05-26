from typing import List, Dict, Tuple
import hashlib
import structlog
from .embeddings import get_embeddings_batch, cosine_similarity
from ..models.schemas import ProductCreate

log = structlog.get_logger()

SIMILARITY_THRESHOLD = 0.88


async def group_similar_products(
    products: List[ProductCreate],
) -> Dict[str, List[ProductCreate]]:
    """
    Groups products from different stores that represent the same physical item.
    Returns a dict of group_id -> [products].
    """
    if not products:
        return {}

    texts = [f"{p.title} {p.brand or ''} {p.model or ''}".strip() for p in products]
    embeddings = await get_embeddings_batch(texts)

    groups: Dict[str, List[Tuple[int, ProductCreate]]] = {}
    assigned: Dict[int, str] = {}

    for i, (product, emb_i) in enumerate(zip(products, embeddings)):
        if i in assigned:
            continue

        group_id = _make_group_id(product)
        groups[group_id] = [(i, product)]
        assigned[i] = group_id

        for j in range(i + 1, len(products)):
            if j in assigned:
                continue
            sim = cosine_similarity(emb_i, embeddings[j])
            if sim >= SIMILARITY_THRESHOLD:
                groups[group_id].append((j, products[j]))
                assigned[j] = group_id

    return {gid: [p for _, p in items] for gid, items in groups.items()}


def _make_group_id(product: ProductCreate) -> str:
    key = f"{product.title.lower()[:50]}"
    return hashlib.md5(key.encode()).hexdigest()[:12]
