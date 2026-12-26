# Essai : import d'un sprite, flipbook, Blueprint ecrit en DSL. Tout va dans /Game/Essai.
import json
import os
import traceback

import unreal

SORTIE = r".\Outils\sonde"
SPRITE = r".\dessin\sprites_ms\emilie_repos.png"
journal = []


def note(*a):
    t = " ".join(str(x) for x in a)
    journal.append(t)
    print("ESSAI", t)


def etape(nom, f):
    try:
        r = f()
        note("OK", nom, r)
        return r
    except Exception:
        note("ECHEC", nom, traceback.format_exc())


def outil(jeu, nom, **args):
    r = unreal.ToolsetRegistry.execute_tool(jeu, nom, json.dumps(args))
    infos = {}
    for m in dir(r):
        if m.startswith("_"):
            continue
        if m in ("value", "error", "is_complete", "get_value", "get_error", "completed", "b_is_complete"):
            v = getattr(r, m)
            infos[m] = v() if callable(v) else v
    return infos or [m for m in dir(r) if not m.startswith("_")]


def importe():
    t = unreal.AssetImportTask()
    t.filename = SPRITE
    t.destination_path = "/Game/Essai"
    t.destination_name = "T_Repos"
    t.automated = True
    t.replace_existing = True
    t.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    return unreal.load_asset("/Game/Essai/T_Repos")


def sprite():
    tex = unreal.load_asset("/Game/Essai/T_Repos")
    f = unreal.PaperSpriteFactory()
    s = unreal.AssetToolsHelpers.get_asset_tools().create_asset("S_Repos", "/Game/Essai", unreal.PaperSprite, f)
    for p in ("source_texture", "source_uv", "source_dimension", "pixels_per_unreal_unit", "pivot_mode",
              "custom_pivot_point", "sprite_collision_domain", "default_material"):
        try:
            note("  prop", p, s.get_editor_property(p))
        except Exception as e:
            note("  prop", p, "INACCESSIBLE", str(e)[:140])
    s.set_editor_property("source_texture", tex)
    s.set_editor_property("source_dimension", unreal.Vector2D(tex.blueprint_get_size_x(), tex.blueprint_get_size_y()))
    unreal.EditorAssetLibrary.save_loaded_asset(s)
    return s


def flipbook():
    f = unreal.PaperFlipbookFactory()
    b = unreal.AssetToolsHelpers.get_asset_tools().create_asset("F_Repos", "/Game/Essai", unreal.PaperFlipbook, f)
    k = unreal.PaperFlipbookKeyFrame()
    k.set_editor_property("sprite", unreal.load_asset("/Game/Essai/S_Repos"))
    k.set_editor_property("frame_run", 1)
    b.set_editor_property("key_frames", [k])
    b.set_editor_property("frames_per_second", 10.0)
    unreal.EditorAssetLibrary.save_loaded_asset(b)
    return b.get_num_frames()


def blueprint():
    bp = unreal.BlueprintToolset.create("/Game/Essai", "BP_Essai", unreal.PaperCharacter)
    unreal.BlueprintToolset.add_variable(bp, "Etoiles", "Integer")
    unreal.BlueprintToolset.compile_blueprint(bp)
    return bp


DSL = """(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind _v (`Actor.GetVelocity`))
  (if (> (.x _v) 1.0)
    (set `self.Etoiles` (+ (`self.Etoiles`) 1))))
"""

for d in ("/Game/Essai",):
    if unreal.EditorAssetLibrary.does_directory_exist(d):
        unreal.EditorAssetLibrary.delete_directory(d)
etape("import", importe)
etape("sprite", sprite)
etape("flipbook", flipbook)
etape("blueprint", blueprint)

schemas = json.loads(unreal.ToolsetRegistry.get_all_toolset_json_schemas())
noms = [s.get("name") for s in schemas] if isinstance(schemas, list) else list(schemas)
note("jeux d'outils", noms)
jeu = next((n for n in noms if n and "BlueprintDsl" in n), None)
note("jeu DSL", jeu)
if jeu:
    A = "/Game/Essai/BP_Essai.BP_Essai"
    note("ECRITURE", etape("write", lambda: outil(jeu, "Write", AssetPath=A, Dsl=DSL, Scope="EventGraph")))
    note("COMPILE", etape("compile", lambda: unreal.BlueprintToolset.compile_blueprint(unreal.load_asset(A))))
    note("LECTURE", etape("read", lambda: outil(jeu, "Read", AssetPath=A, Scope="", bIncludePositions=False)))
open(os.path.join(SORTIE, "essai.txt"), "w", encoding="utf-8").write("\n".join(journal))
