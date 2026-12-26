# Construit le jeu complet dans /Game/Emilie a partir de ImportUE. Lance par UnrealEditor-Cmd -run=pythonscript.
# Variable d'environnement EMILIE_ETAPE : tout (defaut), images, code
import json
import os
import time
import traceback

import unreal

U = r".\ImportUE"; JOURNAL = r".\Outils\sonde\construit_jeu.txt"; G = "/Game/Emilie"; BP = G + "/BP_Jeu.BP_Jeu"
J = json.load(open(U + r"\jeu_ue.json", encoding="utf-8")); etape = os.environ.get("EMILIE_ETAPE", "tout")
EAL, BT = unreal.EditorAssetLibrary, unreal.BlueprintToolset; outils = unreal.AssetToolsHelpers.get_asset_tools(); T0 = time.time(); F = open(JOURNAL, "w", encoding="utf-8")


def note(*a):
    F.write(f"{time.time() - T0:.0f}s " + " ".join(str(x) for x in a) + "\n"); F.flush()


def importe(sous, ext):
    # seulement ce qui a change depuis le dernier import
    M = os.path.join(U, f"_{sous}.json"); vus = json.load(open(M)) if os.path.exists(M) else {}; taches = []; date = {}
    for f in sorted(os.listdir(os.path.join(U, sous))):
        p = os.path.join(U, sous, f); n, e = os.path.splitext(f); d = round(os.path.getmtime(p))
        if e != ext or (vus.get(n) == d and EAL.does_asset_exist(f"{G}/{sous}/{n}")):
            continue
        t = unreal.AssetImportTask(); t.filename = p; t.destination_path, t.destination_name = f"{G}/{sous}", n; t.automated = t.replace_existing = True; t.save = False; taches.append(t); date[n] = d
    for k in range(0, len(taches), 40):
        outils.import_asset_tasks(taches[k:k + 40])
        for t in taches[k:k + 40]:
            o = unreal.load_asset(f"{G}/{sous}/{t.destination_name}")
            if o is None:
                raise RuntimeError("import rate : " + t.filename)
            if isinstance(o, unreal.Texture2D):
                o.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST if sous in ("tex", "couches") else unreal.TextureFilter.TF_BILINEAR); o.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
                o.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7 if sous == "couches" else unreal.TextureCompressionSettings.TC_EDITOR_ICON); o.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_PIXELS2D); o.set_editor_property("never_stream", True)
            elif t.destination_name.startswith("mus_"):
                o.set_editor_property("looping", True)
            EAL.save_loaded_asset(o); vus[t.destination_name] = date[t.destination_name]
        json.dump(vus, open(M, "w"))
    note(sous, len(taches), "importes")


def outil(nom, **a):
    r = unreal.ToolsetRegistry.execute_tool("BlueprintToolsets.BlueprintDslToolset", nom, json.dumps(a))
    if r.error:
        raise RuntimeError(r.error[:3000])
    return json.loads(r.value)["returnValue"]


def ecrit(dsl):
    return [w for w in outil("Write", AssetPath=BP, Dsl=dsl, Scope="EventGraph").get("warnings", []) if "it was kept" not in w]


K = "KismetArrayLibrary.Array_Get"
touche = lambda nom, t="IsInputKeyDown": f'(`PlayerController.{t}` (`self.Joueur`) (struct :`KeyName` "{nom}"))'
OU = lambda noms, plus="": "(or " + " ".join(touche(n) for n in noms) + plus + ")"
axe = lambda n, c: f' ({c[0]} (`PlayerController.GetInputAnalogKeyState` (`self.Joueur`) (struct :`KeyName` "{n}")) {c[1:]})'
NEUF = "WasInputKeyJustPressed"
VOL = "(select `bool` (`self.muet`) :`true` 0.001 :`false` %s :!type \"Float\")"
def commandes(v, lettres, manette, j="Joueur"):
    """Une ligne par commande : touches du clavier (toujours lues sur le premier controleur) et manette du joueur j."""
    r = []
    for c, k in zip(("tg", "td", "th", "tb", "ts", "tx", "tc"), lettres):
        m = {"tg": ("Gamepad_DPad_Left",), "td": ("Gamepad_DPad_Right",), "th": ("Gamepad_DPad_Up",), "tb": ("Gamepad_DPad_Down",), "ts": ("Gamepad_FaceButton_Bottom", "Gamepad_FaceButton_Right"), "tx": ("Gamepad_FaceButton_Left", "Gamepad_FaceButton_Top", "Gamepad_RightTrigger"), "tc": ("Gamepad_LeftShoulder", "Gamepad_RightShoulder", "Gamepad_LeftTrigger")}[c]
        x = {"tg": ("Gamepad_LeftX", "<-0.4"), "td": ("Gamepad_LeftX", ">0.4"), "th": ("Gamepad_LeftY", ">0.5"), "tb": ("Gamepad_LeftY", "<-0.5")}.get(c)
        e = " ".join(touche(n) for n in k) + ((" " + (" ".join(touche(n) for n in m) + (axe(*x) if x else "")).replace("`self.Joueur`", f"`self.{j}`")) if manette else "")
        r.append(f"(set `self.{v}{c}` " + (e if len(k) == 1 and not manette else f"(or {e})") + ")")   # "or" exige au moins deux termes
    return "\n      ".join(r)


SEUL = (("Left", "Q", "A"), ("Right", "D"), ("Up", "Z", "W"), ("Down", "S"), ("SpaceBar", "K"), ("X", "J", "F", "LeftControl"), ("R", "L"))
DEUX1 = (("Q", "A"), ("D",), ("Z", "W"), ("S",), ("SpaceBar",), ("F", "G"), ("R",)); DEUX2 = (("Left",), ("Right",), ("Up",), ("Down",), ("RightShift", "NumPadZero"), ("Enter", "RightControl", "Decimal"), ("L", "NumPadOne"))
LIT = f"""(event `Lit`
  (if (not (`self.robot`))
    (if (`self.separe`)
      {commandes("", DEUX1, True)}
      (if (`KismetSystemLibrary.IsValid` (`self.Joueur2`))
        {commandes("o", DEUX2, True, "Joueur2")}
        (else {commandes("o", DEUX2, False)}))
      (else {commandes("", SEUL, True)}))
    (set `self.to` {OU(("Enter", "Gamepad_Special_Right"))})
    (if (or {touche("Enter", NEUF)} {touche("Gamepad_Special_Right", NEUF)}) (set `self.vo` true))
    (if (or {touche("Escape", NEUF)} {touche("P", NEUF)} {touche("Gamepad_Special_Right", NEUF)}) (set `self.vp` true))))"""
CAT = lambda *x: x[0] if len(x) == 1 else f"(`KismetStringLibrary.Concat_StrStr` {x[0]} {CAT(*x[1:])})"
WEB = bool(os.environ.get("EMILIE_WEB"))   # export navigateur : pas de widget Chromium, la page autour du jeu porte le panneau (module PontWeb, Essai_web/Source)
JS = lambda s: f"(if (`KismetSystemLibrary.IsValid` (`self.Nav`)) (`WebBrowser.ExecuteJavascript` (`self.Nav`) {s}))"
if WEB:
    JS = lambda s: f"(`PontWeb.PontDit` {s})"
# page de liaison du jeu en ligne : un navigateur Chromium cache, ouvert seulement si le joueur demande a jouer en ligne
PONT = [
    f"""(event `Pont`
  (if (`KismetSystemLibrary.IsValid` (`self.Nav`))
    (if (`self.PretPont`) (`WebBrowser.ExecuteJavascript` (`self.Nav`) "ouvrir()"))
    (else
      (set `self.Nav` (`|GenericCreateObject` :`Class` "/Script/WebBrowserWidget.WebBrowser" :`self` self))
      (add `WebBrowser.OnConsoleMessage` (`self.Nav`) (delegate `Recu`))
      (`GameViewportSubsystem.AddWidget` (subsystem `GameViewportSubsystem`) (`self.Nav`) (struct :`Anchors` (struct :`Minimum` (0 0) :`Maximum` (0 0)) :`Offsets` (struct :`Left` -7 :`Top` -7 :`Right` 8 :`Bottom` 8) :`ZOrder` 50))
      (`WebBrowser.LoadString` (`self.Nav`) (`self.Page`) "https://emilie.local/"))))""",
    f"""(event `Raccroche`
  {JS('"R.quitte()"')})""",
    f"""(event `LitPanneau`
  (if {touche("Gamepad_FaceButton_Right", NEUF)} {JS('"R.ferme()"')})
  (if {touche("Gamepad_FaceButton_Bottom", NEUF)} {JS('"valider()"')}))""",
    """(event `Grand` (params (G :type Boolean))
  (if G
    (`GameViewportSubsystem.SetWidgetSlot` (subsystem `GameViewportSubsystem`) (`self.Nav`) (struct :`Anchors` (struct :`Minimum` (0 0) :`Maximum` (1 1)) :`Offsets` (struct :`Left` 0 :`Top` 0 :`Right` 0 :`Bottom` 0) :`ZOrder` 50))
    (`WidgetBlueprintLibrary.SetInputMode_GameAndUIEx` :`PlayerController` (`self.Joueur`) :`InWidgetToFocus` (`self.Nav`) :`bHideCursorDuringCapture` false)
    (`Widget.SetKeyboardFocus` (`self.Nav`))
    (else
      (`GameViewportSubsystem.SetWidgetSlot` (subsystem `GameViewportSubsystem`) (`self.Nav`) (struct :`Anchors` (struct :`Minimum` (0 0) :`Maximum` (0 0)) :`Offsets` (struct :`Left` -7 :`Top` -7 :`Right` 8 :`Bottom` 8) :`ZOrder` 50))
      (`WidgetBlueprintLibrary.SetInputMode_GameOnly` (`self.Joueur`))))
  (set `PlayerController.bShowMouseCursor` (`self.Joueur`) G))""",
    f"""(event `Recu` (params (Message :type String) (Source :type String) (Line :type Integer))
  (if (`KismetStringLibrary.StartsWith` Message "#")
    (set `self.MOTR` (`KismetStringLibrary.ParseIntoArray` (`KismetStringLibrary.RightChop` Message 1) "," true))
    (for k (range 0 (`KismetMathLibrary.Min` (`KismetArrayLibrary.Array_Length` (`self.MOTR`)) 1400))
      (`KismetArrayLibrary.Array_Set` (`self.REC`) k (`KismetStringLibrary.Conv_StringToDouble` (`{K}` (`self.MOTR`) k))))
    (`self.recoit`)
    (else
      (`KismetSystemLibrary.PrintString` :`InString` (`KismetStringLibrary.Concat_StrStr` "LIGNE " Message) :`bPrintToScreen` false :`bPrintToLog` true)
      (if (`KismetStringLibrary.StartsWith` Message "@page")
        (set `self.PretPont` true)
        (if (`self.lessai`)
          (`WebBrowser.ExecuteJavascript` (`self.Nav`) {CAT('"essai(' + "'" + '"', "(`self.Essai`)", '"' + "'" + ')"')})
          (else (`WebBrowser.ExecuteJavascript` (`self.Nav`) "ouvrir()")))))))""",
    """(event `Pousse` (params (X :type Float))
  (`KismetArrayLibrary.Array_Add` (`self.MOTS`) (`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.Round` (* X 100.0)))))""",
    f"""(event `Emet` (params (N :type Integer))
  (if (== N 0)
    {JS(CAT('"ETAT(["', '(`KismetStringLibrary.JoinStringArray` (`self.MOTS`) ",")', '"])"'))}
    (else {JS(CAT('"MOI("', '(`KismetStringLibrary.JoinStringArray` (`self.MOTS`) ",")', '")"'))}))
  (`KismetArrayLibrary.Array_Clear` (`self.MOTS`)))"""]
if WEB:
    PONT[0] = """(event `Pont`
  (if (`self.PretPont`) (`PontWeb.PontDit` "ouvrir()") (else (`PontWeb.PontOuvre`))))"""
    PONT[3] = """(event `Grand` (params (G :type Boolean))
  (`PontWeb.PontMontre` G)
  (set `PlayerController.bShowMouseCursor` (`self.Joueur`) G))"""
    PONT[4] = PONT[4].replace("(`WebBrowser.ExecuteJavascript` (`self.Nav`) ", "(`PontWeb.PontDit` ")
    PONT.append(f"""(event `Vide`
  (set `self.MESS` (`PontWeb.PontLit`))
  (for m (range 0 (`KismetArrayLibrary.Array_Length` (`self.MESS`)))
    (`self.Recu` (`{K}` (`self.MESS`) m) "" 0)))""")
    LIT = LIT.replace("(event `Lit`\n", "(event `Lit`\n  (`self.Vide`)\n", 1); assert "self.Vide" in LIT and not any("WebBrowser" in x or "self.Nav" in x for x in PONT)
MOTEUR = [
          """(event `Relit`
  (set `self.sauve` -1)
  (for k (range 0 40)
    (if (`GameplayStatics.DoesSaveGameExist` (`KismetStringLibrary.BuildString_Int` "" "carte" k "") 0) (set `self.sauve` k)))
  (if (`GameplayStatics.DoesSaveGameExist` "normal" 0) (set `self.dif` 1)))""",
          """(event `Ecrit` (params (N :type Integer))
  (if (!= N (`self.sauve`))
    (if (>= (`self.sauve`) 0) (`GameplayStatics.DeleteGameInSlot` (`KismetStringLibrary.BuildString_Int` "" "carte" (`self.sauve`) "") 0))
    (`GameplayStatics.SaveGameToSlot` (`GameplayStatics.CreateSaveGameObject` "/Script/Engine.SaveGame") (`KismetStringLibrary.BuildString_Int` "" "carte" N "") 0)
    (set `self.sauve` N)))""",
          """(event `EcritDif` (params (N :type Integer))
  (if (== N 1)
    (`GameplayStatics.SaveGameToSlot` (`GameplayStatics.CreateSaveGameObject` "/Script/Engine.SaveGame") "normal" 0)
    (else (`GameplayStatics.DeleteGameInSlot` "normal" 0))))""",
          """(event `Drapeau` (params (N :type Integer) (V :type Integer))
  (if (== V 1)
    (`GameplayStatics.SaveGameToSlot` (`GameplayStatics.CreateSaveGameObject` "/Script/Engine.SaveGame") (`KismetStringLibrary.BuildString_Int` "" "lettre" N "") 0)
    (else (`GameplayStatics.DeleteGameInSlot` (`KismetStringLibrary.BuildString_Int` "" "lettre" N "") 0))))""",
          f"""(event `Volume`
  (if (`KismetSystemLibrary.IsValid` (`self.Mus`)) (`AudioComponent.SetVolumeMultiplier` (`self.Mus`) {VOL % "(* 0.04 (`self.volm`))"})))""",
f"""(event `Joue` (params (N :type Integer) (V :type Float))
  (if (not (or (`self.robot`) (`self.muet`)))
    (`GameplayStatics.PlaySound2D` (`{K}` (`self.SONS`) N) :`VolumeMultiplier` (* (* V 0.06) (`self.volv`)) :`PitchMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.96 1.04))))""",
          f"""(event `LaMusique` (params (N :type Integer))
  (if (!= N (`self.MusEnCours`))
    (set `self.MusEnCours` N)
    (if (`KismetSystemLibrary.IsValid` (`self.Mus`)) (`AudioComponent.Stop` (`self.Mus`)))
    (if (>= N 0) (set `self.Mus` (`GameplayStatics.SpawnSound2D` (`{K}` (`self.MUSIQUES`) N) :`VolumeMultiplier` {VOL % "(* 0.04 (`self.volm`))"})))))""",
          f"""(event `Tais`
  (if (`KismetSystemLibrary.IsValid` (`self.VoixEnCours`)) (`AudioComponent.Stop` (`self.VoixEnCours`)))
  (if (`KismetSystemLibrary.IsValid` (`self.Mus`)) (`AudioComponent.SetVolumeMultiplier` (`self.Mus`) {VOL % "(* 0.04 (`self.volm`))"})))""",
          f"""(event `Voix` (params (N :type Integer))
  (`self.Tais`)
  (set `self.VoixEnCours` (`GameplayStatics.SpawnSound2D` (`{K}` (`self.VOIXS`) N) :`VolumeMultiplier` {VOL % "(* 0.1 (`self.volv`))"}))
  (if (`KismetSystemLibrary.IsValid` (`self.Mus`)) (`AudioComponent.SetVolumeMultiplier` (`self.Mus`) {VOL % "(* 0.014 (`self.volm`))"})))""",
          """(event `Journal` (params (M :type String) (A :type Float) (B :type Float))
  (`KismetSystemLibrary.PrintString` :`InString` (`KismetStringLibrary.Concat_StrStr` M (`KismetStringLibrary.Conv_VectorToString` (`KismetMathLibrary.MakeVector` A B 0.0))) :`bPrintToScreen` false :`bPrintToLog` true))""",
          """(event `Rect` (params (R :type Float) (V :type Float) (B :type Float) (A :type Float) (X :type Float) (Y :type Float) (W :type Float) (H :type Float))
  (`self.DrawRect` (`KismetMathLibrary.MakeColor` R V B A) (+ (`self.ox`) (* X (`self.ech`))) (+ (`self.oy`) (* Y (`self.ech`))) (* W (`self.ech`)) (* H (`self.ech`))))""",
          f"""(event `Tuile` (params (N :type Integer) (X :type Float) (Y :type Float) (W :type Float) (H :type Float) (U :type Float) (V :type Float) (UW :type Float) (VH :type Float) (Alpha :type Float) (Rot :type Float) (PX :type Float) (PY :type Float) (Additif :type Boolean))
  (`self.DrawTexture` :`Texture` (`{K}` (`self.TEXTURES`) N)
    :`ScreenX` (`KismetMathLibrary.Conv_IntToDouble` (`KismetMathLibrary.Round` (+ (`self.ox`) (* X (`self.ech`))))) :`ScreenY` (`KismetMathLibrary.Conv_IntToDouble` (`KismetMathLibrary.Round` (+ (`self.oy`) (* Y (`self.ech`)))))
    :`ScreenW` (* W (`self.ech`)) :`ScreenH` (* H (`self.ech`)) :`TextureU` U :`TextureV` V :`TextureUWidth` UW :`TextureVHeight` VH
    :`TintColor` (`KismetMathLibrary.MakeColor` 1.0 1.0 1.0 Alpha) :`BlendMode` (select `bool` Additif :`true` "BLEND_Additive" :`false` "BLEND_Translucent" :!type "EBlendMode Enum")
    :`Rotation` Rot :`RotPivot` (`KismetMathLibrary.MakeVector2D` PX PY)))""",
          """(event `Prepare`
  (set `self.Joueur` (`GameplayStatics.GetPlayerController` 0))
  (set `self.second` (!= (`self.GetOwningPlayerController`) (`self.Joueur`)))
  (`GameplayStatics.SetForceDisableSplitscreen` true) (if (not (`self.second`)) (set `self.Joueur2` (`GameplayStatics.CreatePlayer` 1 true)))
  (set `self.MusEnCours` -2)
  (`KismetSystemLibrary.ExecuteConsoleCommand` "ShowFlag.Tonemapper 0")
  (set `self.duo` (`KismetSystemLibrary.ParseParam` (`KismetSystemLibrary.GetCommandLine`) "duo"))
  (set `self.visite` (`KismetSystemLibrary.ParseParam` (`KismetSystemLibrary.GetCommandLine`) "visite"))
  (set `self.robot` (`KismetSystemLibrary.ParseParam` (`KismetSystemLibrary.GetCommandLine`) "robot"))
  (set `self.carte0` (`KismetStringLibrary.Conv_StringToInt` (`KismetSystemLibrary.ParseParamValue` (`KismetSystemLibrary.GetCommandLine`) "carte=")))
  (set `self.Essai` (`KismetSystemLibrary.ParseParamValue` (`KismetSystemLibrary.GetCommandLine`) "ligne="))
  (set `self.lessai` (!= (`self.Essai`) "")))""",
          LIT] + PONT


def textures():
    r = [unreal.load_asset(f"{G}/{t}") for t in J["tex"]]
    for i, t in enumerate(r):
        if t is None:
            note("TEXTURE ABSENTE", J["tex"][i]); r[i] = unreal.load_asset(G + "/tex/titre")
    return r


def code():
    for a in (G + "/Jeu", G + "/BP_ModeJeu", BP.split(".")[0]):  # du dependant vers sa source, sinon la suppression est refusee
        if EAL.does_asset_exist(a):
            EAL.delete_asset(a)
    bp = BT.create(G, "BP_Jeu", unreal.HUD); O = " Object Reference"
    for v, t in {**J["variables"], "Joueur": "PlayerController" + O, "Joueur2": "PlayerController" + O, "Mus": "AudioComponent" + O, "VoixEnCours": "AudioComponent" + O, "MusEnCours": "Integer", **({} if WEB else {"Nav": "WebBrowser" + O, "Page": "String"}), "Essai": "String", "PretPont": "Boolean", "MOTS": "Array of String", "MOTR": "Array of String", "MESS": "Array of String", "SONS": "Array of SoundBase" + O, "MUSIQUES": "Array of SoundBase" + O,
                 "VOIXS": "Array of SoundBase" + O, "TEXTURES": "Array of Texture2D" + O}.items():
        BT.add_variable(bp, v, t)
    BT.compile_blueprint(bp); note("variables", len(J["variables"]))
    # signatures d'abord : chaque evenement existe avant d'etre appele
    noms = {"debut": 0, "tick": 0, "dessin": 0}; tetes = []
    for d in MOTEUR + [d for n, d in J["dsl"].items() if n not in noms]:
        i = d.index("(event"); k = d.find("(params"); fin = d.index("`", d.index("`") + 1) + 1
        if 0 <= k < fin + 5:
            q, p = 0, k
            while True:
                q += {"(": 1, ")": -1}.get(d[p], 0); p += 1
                if q == 0:
                    break
            tetes.append(d[i:p] + " _)")
        else:
            tetes.append(d[i:fin] + " _)")
    note("tetes", ecrit("\n".join(tetes))); rates = 0
    tout = MOTEUR + list(J["dsl"].values())
    try:
        note("ecriture groupee", ecrit("\n".join(tout))); tout = []
    except Exception as e:
        note("!!! groupee, reprise un par un :", str(e)[:1500])
    for d in tout:
        t = time.time()
        try:
            w = ecrit(d); note("ok", d[7:40].split("\n")[0], f"{time.time() - t:.1f}s", w or "")
        except Exception as e:
            rates += 1; note("!!!", d[:60], str(e)[:1800])
    if rates:
        raise RuntimeError(f"{rates} evenements refuses")
    bp = unreal.load_asset(BP); note("compile", list(BT.compile_blueprint(bp))); o = BT.get_default_object(bp); lis = lambda s, l: [unreal.load_asset(f"{G}/{s}/{n}") for n in l]
    for k, v in {**J["valeurs"], **({} if WEB else {"Page": open(U + r"\pont.html", encoding="utf-8").read()}), "SONS": lis("sons", J["sons"]), "MUSIQUES": lis("sons", J["mus"]), "VOIXS": lis("sons", J["voix"]), "TEXTURES": textures()}.items():
        if isinstance(v, list) and None in v:
            raise RuntimeError(f"{k} : {v.count(None)} fichiers absents")
        o.set_editor_property(k, v)
    EAL.save_loaded_asset(bp); m = BT.create(G, "BP_ModeJeu", unreal.GameModeBase); BT.compile_blueprint(m); d = BT.get_default_object(m)
    d.set_editor_property("hud_class", unreal.load_object(None, BP + "_C")); d.set_editor_property("default_pawn_class", unreal.DefaultPawn.static_class()); EAL.save_loaded_asset(m); note("valeurs posees")
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if EAL.does_asset_exist("/Game/Emilie/Jeu"):
        EAL.delete_asset("/Game/Emilie/Jeu")
    les.new_level("/Game/Emilie/Jeu"); w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); w.get_world_settings().set_editor_property("default_game_mode", unreal.load_object(None, G + "/BP_ModeJeu.BP_ModeJeu_C"))
    acts.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, 0, 100)); note("niveau", unreal.EditorLoadingAndSavingUtils.save_map(w, "/Game/Emilie/Jeu"))


try:
    if etape != "code":
        importe("tex", ".png"); importe("texte", ".png"); importe("couches", ".png"); importe("sons", ".wav")
    if etape != "images":
        code()
    note("CONSTRUCTION FINIE")
except Exception:
    note("ECHEC", traceback.format_exc())
F.close()
