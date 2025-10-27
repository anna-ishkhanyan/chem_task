import redis
import json
from typing import Optional, Dict, Iterator

REDIS_HOST = "redis"
REDIS_PORT = 6379
REDIS_DB = 0

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)

MOLECULES_KEY = "molecules"            # Redis hash: id -> smiles
SEARCH_CACHE_PREFIX = "search_cache:"   # string: query -> JSON result

# Molecule CRUD
def add_molecule(mol_id: str, smiles: str) -> None:
    r.hset(MOLECULES_KEY, mol_id, smiles)

def get_molecule(mol_id: str) -> Optional[str]:
    return r.hget(MOLECULES_KEY, mol_id)

def update_molecule(mol_id: str, smiles: str) -> bool:
    if r.hexists(MOLECULES_KEY, mol_id):
        r.hset(MOLECULES_KEY, mol_id, smiles)
        return True
    return False

def delete_molecule(mol_id: str) -> bool:
    return r.hdel(MOLECULES_KEY, mol_id) == 1

def list_molecules(limit: Optional[int] = None) -> Iterator[Dict[str,str]]:
    # iterate over hash in batches (HSCAN) to avoid fetching everything
    cursor = 0
    seen = 0
    while True:
        cursor, data = r.hscan(MOLECULES_KEY, cursor=cursor, count=100)
        for k, v in data.items():
            yield {"id": k, "smiles": v}
            seen += 1
            if limit and seen >= limit:
                return
        if cursor == 0:
            break

# Search cache
def get_cached_search(key: str):
    payload = r.get(SEARCH_CACHE_PREFIX + key)
    return json.loads(payload) if payload else None

def set_cached_search(key: str, value, expiration_seconds: int = 60):
    r.setex(SEARCH_CACHE_PREFIX + key, expiration_seconds, json.dumps(value))