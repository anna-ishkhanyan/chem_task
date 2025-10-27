from pydantic import BaseModel

class MoleculeIn(BaseModel):
    id: str
    smiles: str

class MoleculeOut(BaseModel):
    id: str
    smiles: str