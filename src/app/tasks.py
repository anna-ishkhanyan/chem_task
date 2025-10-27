from .celery_app import celery
from .storage import list_molecules, get_cached_search, set_cached_search
from .utils import has_substructure
import hashlib
import time

@celery.task(bind=True)
def substructure_search_task(self, query_smiles: str):
    """
    Perform substructure search across all stored molecules.
    Returns list of molecule ids that match and optionally their smiles.
    """
    cache_key = hashlib.sha1(query_smiles.encode()).hexdigest()
    cached = get_cached_search(cache_key)
    if cached is not None:
        return {"source": "cache", "results": cached}

    results = []
    # stream through molecules (iterator)
    for entry in list_molecules():
        mid = entry["id"]
        smiles = entry["smiles"]
        try:
            if has_substructure(smiles, query_smiles):
                results.append({"id": mid, "smiles": smiles})
        except Exception:
            # ignore malformed SMILES or continue; could log
            continue

    # cache results for 5 minutes
    set_cached_search(cache_key, results, expiration_seconds=300)
    return {"source": "computed", "results": results}
