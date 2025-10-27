from app.utils import has_substructure

def test_benzene_in_toluene():
    toluene = "Cc1ccccc1"
    benzene = "c1ccccc1"
    assert has_substructure(toluene, benzene) is True

def test_carboxylic_in_acetic():
    acetic = "CC(=O)O"
    carboxy = "C(=O)O"
    assert has_substructure(acetic, carboxy) is True

def test_negative_case():
    methane = "C"
    benzene = "c1ccccc1"
    assert has_substructure(methane, benzene) is False
