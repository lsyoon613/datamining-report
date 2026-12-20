"""
chem_utils.py
-------------
Shared helpers for the chemical identifier unification:

* a throttled, retrying HTTP layer with an on-disk SQLite cache
  (so a rerun of the pipeline never hits the network twice), and
* RDKit standardisation of SMILES / InChI into one canonical record.

External services used
  PubChem PUG REST   https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest
  ChEMBL REST        https://www.ebi.ac.uk/chembl/api/data
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
import time
from pathlib import Path
from urllib.parse import quote

import requests
from rdkit import Chem, RDLogger
from rdkit.Chem import Crippen, Descriptors, rdMolDescriptors
from rdkit.Chem.MolStandardize import rdMolStandardize

RDLogger.DisableLog("rdApp.*")

_UNCHARGER = rdMolStandardize.Uncharger()
_TAUTOMER = rdMolStandardize.TautomerEnumerator()
_TAUT_LOCK = threading.Lock()

ROOT = Path(__file__).resolve().parents[3]
CACHE_DIR = ROOT / "experiment" / "_cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DB = CACHE_DIR / "http_cache.sqlite"
CACHE_DB.parent.mkdir(parents=True, exist_ok=True)

PUBCHEM = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
CHEMBL = "https://www.ebi.ac.uk/chembl/api/data"

_USER_AGENT = "neuro-mix-tox-research/1.0 (academic coursework; contact: student)"


# --------------------------------------------------------------------------- #
# cache
# --------------------------------------------------------------------------- #
class Cache:
    _local = threading.local()

    def __init__(self, path: Path = CACHE_DB):
        self.path = path
        con = sqlite3.connect(path)
        con.execute(
            "CREATE TABLE IF NOT EXISTS http ("
            "key TEXT PRIMARY KEY, status INTEGER, body TEXT, ts REAL)"
        )
        con.commit()
        con.close()
        self._lock = threading.Lock()

    def _con(self):
        con = getattr(self._local, "con", None)
        if con is None:
            con = sqlite3.connect(self.path, timeout=30)
            self._local.con = con
        return con

    def get(self, key: str):
        cur = self._con().execute("SELECT status, body FROM http WHERE key=?", (key,))
        row = cur.fetchone()
        return None if row is None else (row[0], row[1])

    def put(self, key: str, status: int, body: str):
        with self._lock:
            con = self._con()
            con.execute(
                "INSERT OR REPLACE INTO http(key,status,body,ts) VALUES(?,?,?,?)",
                (key, status, body, time.time()),
            )
            con.commit()


CACHE = Cache()


# --------------------------------------------------------------------------- #
# throttled HTTP
# --------------------------------------------------------------------------- #
class RateLimiter:
    def __init__(self, min_interval: float = 0.22):
        self.min_interval = min_interval
        self._next = 0.0
        self._lock = threading.Lock()

    def wait(self):
        with self._lock:
            now = time.monotonic()
            if now < self._next:
                delay = self._next - now
            else:
                delay = 0.0
            self._next = max(now, self._next) + self.min_interval
        if delay:
            time.sleep(delay)


PUBCHEM_LIMITER = RateLimiter(0.22)   # <= 4.5 req/s (PubChem asks for <= 5)
CHEMBL_LIMITER = RateLimiter(0.10)


def _session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": _USER_AGENT})
    return s


SESSION = _session()


def _request(url, *, params=None, data=None, limiter=PUBCHEM_LIMITER, retries=4):
    """Cached GET/POST returning (status, text)."""
    key = url
    if params:
        key += "?" + "&".join(f"{k}={v}" for k, v in sorted(params.items()))
    if data:
        key += "#" + hashlib.sha1(str(data).encode()).hexdigest()

    hit = CACHE.get(key)
    if hit is not None:
        return hit

    last = None
    for attempt in range(retries):
        limiter.wait()
        try:
            if data is None:
                r = SESSION.get(url, params=params, timeout=90)
            else:
                r = SESSION.post(url, data=data, timeout=120,
                                 headers={"Content-Type": "text/plain"})
            if r.status_code in (429, 500, 502, 503, 504):
                last = (r.status_code, r.text[:200])
                wait = 2 ** attempt
                ra = r.headers.get("Retry-After")
                if ra and ra.isdigit():
                    wait = max(wait, int(ra))
                time.sleep(wait)
                continue
            CACHE.put(key, r.status_code, r.text)
            return r.status_code, r.text
        except requests.RequestException as e:
            last = (-1, str(e))
            time.sleep(2 ** attempt)
    return last if last else (-1, "retry exhausted")


# --------------------------------------------------------------------------- #
# PubChem
# --------------------------------------------------------------------------- #
def pubchem_by_cid(cids: list[int]) -> dict[int, dict]:
    """Batch CID -> SMILES / InChIKey / formula."""
    out: dict[int, dict] = {}
    for i in range(0, len(cids), 100):
        chunk = cids[i:i + 100]
        url = f"{PUBCHEM}/compound/cid/property/SMILES,InChIKey,MolecularFormula,InChI/JSON"
        status, text = _request(url, params={"cid": ",".join(map(str, chunk))})
        if status != 200:
            # fall back to one-by-one so a single bad CID does not kill the chunk
            for cid in chunk:
                s2, t2 = _request(f"{PUBCHEM}/compound/cid/{cid}/property/SMILES,InChIKey,MolecularFormula,InChI/JSON")
                if s2 == 200:
                    p = json.loads(t2)["PropertyTable"]["Properties"][0]
                    out[int(p["CID"])] = p
            continue
        for p in json.loads(text)["PropertyTable"]["Properties"]:
            out[int(p["CID"])] = p
    return out


def pubchem_by_inchikey(ik: str) -> dict | None:
    status, text = _request(f"{PUBCHEM}/compound/inchikey/{quote(ik, safe='')}/property/SMILES,InChIKey,MolecularFormula,InChI/JSON")
    if status != 200:
        return None
    try:
        return json.loads(text)["PropertyTable"]["Properties"][0]
    except (KeyError, IndexError, json.JSONDecodeError):
        return None


def pubchem_by_name(name: str) -> list[dict]:
    """Name (or CAS RN) -> candidate PubChem records (0, 1 or many)."""
    status, text = _request(f"{PUBCHEM}/compound/name/{quote(str(name), safe='')}/property/SMILES,InChIKey,MolecularFormula,InChI/JSON")
    if status != 200:
        return []
    try:
        return json.loads(text)["PropertyTable"]["Properties"]
    except (KeyError, json.JSONDecodeError):
        return []


# --------------------------------------------------------------------------- #
# ChEMBL
# --------------------------------------------------------------------------- #
def chembl_by_ids(ids: list[str]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    ids = [i for i in ids if i and str(i).startswith("CHEMBL")]

    def fetch(chunk):
        status, text = _request(
            f"{CHEMBL}/molecule.json",
            params={"molecule_chembl_id__in": ",".join(chunk), "limit": len(chunk),
                    "only": "molecule_chembl_id,molecule_structures,pref_name"},
            limiter=CHEMBL_LIMITER, retries=3)
        if status != 200:
            return 0
        try:
            for m in json.loads(text).get("molecules", []):
                out[m["molecule_chembl_id"]] = m
            return len(json.loads(text).get("molecules", []))
        except json.JSONDecodeError:
            return 0

    for i in range(0, len(ids), 100):
        chunk = ids[i:i + 100]
        if fetch(chunk) >= len(chunk):
            continue
        # retry in smaller blocks, then one by one
        for j in range(0, len(chunk), 25):
            sub = chunk[j:j + 25]
            if fetch(sub) >= len(sub):
                continue
            for single in sub:
                status, text = _request(f"{CHEMBL}/molecule/{single}.json",
                                        limiter=CHEMBL_LIMITER, retries=3)
                if status == 200:
                    try:
                        out[single] = json.loads(text)
                    except json.JSONDecodeError:
                        pass
    return out


# --------------------------------------------------------------------------- #
# RDKit standardisation
# --------------------------------------------------------------------------- #
def _standardise(mol) -> dict | None:
    if mol is None:
        return None
    frags = Chem.GetMolFrags(mol, asMols=True, sanitizeFrags=True)
    n_frag = len(frags)
    if n_frag > 1:                       # salt / mixture -> keep the largest part
        mol = max(frags, key=lambda m: m.GetNumHeavyAtoms())
    try:
        mol = rdMolStandardize.Cleanup(mol)   # normalise functional groups
        mol = _UNCHARGER.uncharge(mol)        # salt/zwitterion -> neutral parent
        Chem.SanitizeMol(mol)
        smi = Chem.MolToSmiles(mol, isomericSmiles=True)
        smi_flat = Chem.MolToSmiles(mol, isomericSmiles=False)
        inchi = Chem.MolToInchi(mol)
        ik = Chem.InchiToInchiKey(inchi) if inchi else ""
    except Exception:
        return None
    if not ik:
        return None

    # ---- tautomer-insensitive merge key -------------------------------------
    # The stored structure is never tautomerised (that would drop stereocentres
    # next to the tautomeric site).  Instead a canonical tautomer is built on a
    # copy and used only as a de-duplication key.  If tautomerisation changes
    # the ring system or destroys defined stereochemistry, the key falls back to
    # the unmodified InChIKey.
    merge_ik, tautomer_used = ik, False
    if mol.GetNumHeavyAtoms() <= 60:
        try:
            with _TAUT_LOCK:
                tm = _TAUTOMER.Canonicalize(mol)
            same_rings = tm.GetRingInfo().NumRings() == mol.GetRingInfo().NumRings()
            st_before = len(Chem.FindMolChiralCenters(mol, includeUnassigned=False))
            st_after = len(Chem.FindMolChiralCenters(tm, includeUnassigned=False))
            t_inchi = Chem.MolToInchi(tm)
            t_ik = Chem.InchiToInchiKey(t_inchi) if t_inchi else ""
            if t_ik and same_rings and st_after >= st_before:
                merge_ik, tautomer_used = t_ik, (t_ik != ik)
        except Exception:
            pass

    return {
        "smiles": smi,
        "smiles_flat": smi_flat,
        "inchi": inchi,
        "inchikey": ik,
        "inchikey_skeleton": ik.split("-")[0],
        "merge_key": merge_ik,
        "merge_skeleton": merge_ik.split("-")[0],
        "tautomer_changed": tautomer_used,
        "formula": rdMolDescriptors.CalcMolFormula(mol),
        "mw": round(Descriptors.MolWt(mol), 3),
        "heavy_atoms": mol.GetNumHeavyAtoms(),
        "n_fragments_input": n_frag,
        "formal_charge": Chem.GetFormalCharge(mol),
        "n_stereo_centers": len(Chem.FindMolChiralCenters(mol, includeUnassigned=True, useLegacyImplementation=False)),
        "n_defined_stereo": len(Chem.FindMolChiralCenters(mol, includeUnassigned=False, useLegacyImplementation=False)),
        "tpsa": round(Descriptors.TPSA(mol), 3),
        "clogp": round(Crippen.MolLogP(mol), 3),
        "hbd": Descriptors.NumHDonors(mol),
        "hba": Descriptors.NumHAcceptors(mol),
        "rotb": Descriptors.NumRotatableBonds(mol),
        "rings": rdMolDescriptors.CalcNumRings(mol),
        "fsp3": round(rdMolDescriptors.CalcFractionCSP3(mol), 3),
    }


def std_from_smiles(smiles: str) -> dict | None:
    try:
        return _standardise(Chem.MolFromSmiles(str(smiles)))
    except Exception:
        return None


def std_from_inchi(inchi: str) -> dict | None:
    try:
        return _standardise(Chem.MolFromInchi(str(inchi)))
    except Exception:
        return None
