"""Append either/both AUTO MIND asset collections without changing the source library."""
from pathlib import Path
import bpy

def append_characters(asset_blend, names=("Leo","Emma"), target=None):
    """Call from an open episode; changes memory only, never saves/overwrites projects."""
    source=Path(asset_blend).expanduser().resolve(strict=True)
    if bpy.data.filepath and source==Path(bpy.data.filepath).resolve():
        raise ValueError("Carga los personajes en otra escena, no en la biblioteca original.")
    names=tuple(names)
    if not names or len(set(names))!=len(names) or any(n not in ("Leo","Emma") for n in names):
        raise ValueError("Elige Leo, Emma o ambos, sin duplicados.")
    target=target or bpy.context.scene.collection
    coll_names=["AUTO MIND | "+n for n in names]
    if any(n in bpy.data.collections for n in coll_names):
        raise ValueError("Una colección ya está en el proyecto; no se ha importado un duplicado.")
    with bpy.data.libraries.load(str(source),link=False) as (available,load):
        missing=set(coll_names)-set(available.collections)
        if missing:raise ValueError("La biblioteca no contiene: "+", ".join(sorted(missing)))
        load.collections=coll_names
    for collection in load.collections:target.children.link(collection)
    return load.collections
