from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

def mol_from_smiles(smiles: str):
    mol = Chem.MolFromSmiles(smiles)
    return mol

def has_substructure(target_smiles: str, query_smiles: str) -> bool:
    target = mol_from_smiles(target_smiles)
    query = mol_from_smiles(query_smiles)
    if target is None or query is None:
        return False
    return target.HasSubstructMatch(query)
