from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional
from .schemas import MoleculeIn, MoleculeOut
from .storage import add_molecule, get_molecule, update_molecule, delete_molecule, list_molecules, get_cached_search, set_cached_search
from .utils import has_substructure
from .tasks import substructure_search_task
from .celery_app import celery
import hashlib

app = FastAPI(title="Molecule Registry - Substructure Search")

@app.post("/molecules/", status_code=201)
def create_molecule(m: MoleculeIn):
    if get_molecule(m.id):
        raise HTTPException(status_code=409, detail="Molecule id already exists")
    add_molecule(m.id, m.smiles)
    return {"id": m.id, "smiles": m.smiles}

@app.get("/molecules/{mol_id}", response_model=MoleculeOut)
def read_molecule(mol_id: str):
    smiles = get_molecule(mol_id)
    if smiles is None:
        raise HTTPException(status_code=404, detail="Not found")
    return {"id": mol_id, "smiles": smiles}

@app.put("/molecules/{mol_id}")
def put_molecule(mol_id: str, payload: MoleculeIn):
    ok = update_molecule(mol_id, payload.smiles)
    if not ok:
        raise HTTPException(status_code=404, detail="Not found")
    return {"id": mol_id, "smiles": payload.smiles}

@app.delete("/molecules/{mol_id}")
def remove_molecule(mol_id: str):
    ok = delete_molecule(mol_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Not found")
    return {"detail": "deleted"}

@app.get("/molecules/")
def all_molecules(limit: Optional[int] = Query(None, description="Limit number of returned molecules")):
    items = []
    for e in list_molecules(limit=limit):
        items.append(e)
    return {"count": len(items), "molecules": items}

# Synchronous search (checks Redis cache first)
@app.get("/search/")
def search_sync(query: str):
    cache_key = hashlib.sha1(query.encode()).hexdigest()
    cached = get_cached_search(cache_key)
    if cached is not None:
        return {"source": "cache", "results": cached}
    # do search across stored molecules (may be slow)
    results = []
    for e in list_molecules():
        if has_substructure(e["smiles"], query):
            results.append(e)
    set_cached_search(cache_key, results, expiration_seconds=60)
    return {"source": "computed", "results": results}

# Start an asynchronous substructure search (returns task id)
@app.post("/search/async")
def start_search_async(query: str):
    task = substructure_search_task.delay(query)
    return {"task_id": task.id, "status": task.status}

# Get async search result by task id (polled by client)
@app.get("/search/async/{task_id}")
def get_search_result(task_id: str):
    async_result = celery.AsyncResult(task_id)
    if async_result.state == "PENDING":
        return {"task_id": task_id, "status": "PENDING"}
    if async_result.state in ("STARTED", "PROGRESS"):
        return {"task_id": task_id, "status": async_result.state}
    if async_result.state == "SUCCESS":
        return {"task_id": task_id, "status": "SUCCESS", "result": async_result.result}
    # FAILED or others
    return {"task_id": task_id, "status": async_result.state, "result": getattr(async_result, "result", None)}
