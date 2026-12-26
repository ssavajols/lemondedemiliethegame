# Construit tout le jeu dans /Game/Jeu : images, animations, Blueprints (ecrits en DSL) et le niveau 1.
# Lance par UnrealEditor-Cmd -run=pythonscript. 1 unite = 1 pixel, plan X (droite) / Z (haut), Y vers la camera.
import json
import math
import os
import traceback

import unreal

IMPORT = r".\Import"
JOURNAL = r".\Outils\sonde\construit.txt"
G = "/Game/Jeu"
infos = json.load(open(IMPORT + r"\infos.json", encoding="utf-8"))
EAL, BT = unreal.EditorAssetLibrary, unreal.BlueprintToolset
outils = unreal.AssetToolsHelpers.get_asset_tools()
lignes = []


def note(*a):
    lignes.append(" ".join(str(x) for x in a))


def importe(dossier, dest):
    taches = []
    for f in sorted(os.listdir(os.path.join(IMPORT, dossier))):
        t = unreal.AssetImportTask()
        t.filename = os.path.join(IMPORT, dossier, f)
        t.destination_path, t.destination_name = dest, os.path.splitext(f)[0]
        t.automated = t.replace_existing = True
        t.save = False
        taches.append(t)
    outils.import_asset_tasks(taches)
    for t in taches:
        o = unreal.load_asset(f"{dest}/{t.destination_name}")
        if o is None:
            raise RuntimeError("import rate : " + t.filename)
        if isinstance(o, unreal.Texture2D):
            o.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
            o.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
            o.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
            o.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_PIXELS2D)
            o.set_editor_property("never_stream", True)
        EAL.save_loaded_asset(o)


def sprite(nom, tex, l, h, px=None, bas=True, dessous=0):
    s = outils.create_asset("S_" + nom, G + "/Sprites", unreal.PaperSprite, unreal.PaperSpriteFactory())
    s.set_editor_property("source_texture", unreal.load_asset(tex))
    s.set_editor_property("source_dimension", unreal.Vector2D(l, h))
    s.set_editor_property("sprite_collision_domain", unreal.SpriteCollisionMode.NONE)
    if bas:
        s.set_editor_property("pivot_mode", unreal.SpritePivotMode.CUSTOM)
        s.set_editor_property("custom_pivot_point", unreal.Vector2D(round(px), h - round(dessous)))
    EAL.save_loaded_asset(s)
    return s


def anim(nom, images, ips):
    b = outils.create_asset("F_" + nom, G + "/Sprites", unreal.PaperFlipbook, unreal.PaperFlipbookFactory())
    cles = []
    for i in images:
        k = unreal.PaperFlipbookKeyFrame()
        k.set_editor_property("sprite", unreal.load_asset(f"{G}/Sprites/S_{i}"))
        k.set_editor_property("frame_run", 1)
        cles.append(k)
    b.set_editor_property("key_frames", cles)
    b.set_editor_property("frames_per_second", ips)
    EAL.save_loaded_asset(b)


def blueprint(nom, parent, variables=()):
    bp = BT.create(G + "/BP", nom, parent)
    for v, t in variables:
        BT.add_variable(bp, v, t)
    BT.compile_blueprint(bp)
    EAL.save_loaded_asset(bp)
    return bp


def ecrit(nom, dsl):
    A = f"{G}/BP/{nom}.{nom}"
    r = unreal.ToolsetRegistry.execute_tool("BlueprintToolsets.BlueprintDslToolset", "Write",
                                            json.dumps({"AssetPath": A, "Dsl": dsl, "Scope": "EventGraph"}))
    if r.error:
        note("!!! DSL", nom, r.error)
        raise RuntimeError("DSL " + nom)
    al = [w for w in json.loads(r.value)["returnValue"].get("warnings", []) if "it was kept" not in w]
    bp = unreal.load_asset(A)
    note("DSL ok", nom, al, "compile:", list(BT.compile_blueprint(bp)))
    return bp


def defaut(bp, **p):
    o = BT.get_default_object(bp)
    for k, v in p.items():
        o.set_editor_property(k, v)
    EAL.save_loaded_asset(bp)


def tex(chemin):
    return f'"{G}/{chemin}.{chemin.split("/")[-1]}"'


def touche(nom, test="IsInputKeyDown"):
    return f'(`PlayerController.{test}` (`self.Joueur`) (struct :`KeyName` "{nom}"))'


# ---------------------------------------------------------------- Blueprints en DSL
HUD = f"""
(event `self.ReceiveBeginPlay`
  (set `self.Joueur` (`GameplayStatics.GetPlayerController` 0))
  (`KismetSystemLibrary.ExecuteConsoleCommand` "ShowFlag.Tonemapper 0")
  (set `self.Robot` (`KismetSystemLibrary.ParseParam` (`KismetSystemLibrary.GetCommandLine`) "robot"))
  (`GameplayStatics.PlaySound2D` {tex("Sons/musique")} :`VolumeMultiplier` 0.35)
  (`self.LanceCine` 0 5))

(event `LanceCine`
  (params (Debut :type Integer) (Fin :type Integer))
  (set `self.Plan` Debut)
  (set `self.DernierPlan` Fin)
  (set `self.Cine` true)
  (`self.JouePlan`))

(event `JouePlan`
  (set `self.Temps` 0.0)
  (if (< (`self.Plan`) (`KismetArrayLibrary.Array_Length` (`self.Voix`)))
    (set `self.VoixEnCours` (`GameplayStatics.SpawnSound2D` (`KismetArrayLibrary.Array_Get` (`self.Voix`) (`self.Plan`))))))

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  ; Mode robot (option -robot) : captures regulieres puis sortie, pour les tests
  (if (`self.Robot`)
    (set `self.Photo` (+ (`self.Photo`) DeltaSeconds))
    (if (> (`self.Photo`) 1.5)
      (set `self.Photo` 0.0)
      (`KismetSystemLibrary.ExecuteConsoleCommand` "shot showui"))
    (if (> (`GameplayStatics.GetTimeSeconds`) 62.0)
      (`KismetSystemLibrary.QuitGame`)))
  (if (`self.Cine`)
    (set `self.Temps` (+ (`self.Temps`) DeltaSeconds))
    (bind _passe (or (and (`self.Robot`) (> (`self.Temps`) 1.1) (!= (`self.Plan`) 9)) {touche("SpaceBar", "WasInputKeyJustPressed")} {touche("Enter", "WasInputKeyJustPressed")} {touche("Gamepad_FaceButton_Bottom", "WasInputKeyJustPressed")}))
    (if (or _passe (> (`self.Temps`) (`KismetArrayLibrary.Array_Get` (`self.Durees`) (`self.Plan`))))
      (if (`KismetSystemLibrary.IsValid` (`self.VoixEnCours`))
        (`AudioComponent.Stop` (`self.VoixEnCours`)))
      (if (== (`self.Plan`) 9)
        (`GameplayStatics.OpenLevel` "Niveau1")
      (elif (< (`self.Plan`) (`self.DernierPlan`))
        (set `self.Plan` (+ (`self.Plan`) 1))
        (`self.JouePlan`)
      (else
        (set `self.Cine` false)))))))

(event `self.ReceiveDrawHUD`
  (params (SizeX) (SizeY))
  (set `self.Ech` (/ (`KismetMathLibrary.Conv_IntToDouble` SizeX) 640.0))
  (if (`self.Cine`)
    (`self.DrawTexture` (`KismetArrayLibrary.Array_Get` (`self.Images`) (`self.Plan`))
      :`ScreenX` 0.0 :`ScreenY` 0.0
      :`ScreenW` (`KismetMathLibrary.Conv_IntToDouble` SizeX) :`ScreenH` (`KismetMathLibrary.Conv_IntToDouble` SizeY)
      :`TextureU` 0.0 :`TextureV` 0.0 :`TextureUWidth` 1.0 :`TextureVHeight` 1.0)
    (if (< (`self.Temps`) 0.35)
      (`self.DrawRect` (`KismetMathLibrary.MakeColor` 0.0 0.0 0.0 (- 1.0 (/ (`self.Temps`) 0.35)))
        0.0 0.0 (`KismetMathLibrary.Conv_IntToDouble` SizeX) (`KismetMathLibrary.Conv_IntToDouble` SizeY)))
  (else
    (`self.DrawTexture` {tex("Images/etoile_0")}
      :`ScreenX` (* 10.0 (`self.Ech`)) :`ScreenY` (* 8.0 (`self.Ech`)) :`ScreenW` (* 24.0 (`self.Ech`)) :`ScreenH` (* 24.0 (`self.Ech`))
      :`TextureU` 0.0 :`TextureV` 0.0 :`TextureUWidth` 1.0 :`TextureVHeight` 1.0)
    (`self.DrawTexture` {tex("Fonds/chiffres")}
      :`ScreenX` (* 38.0 (`self.Ech`)) :`ScreenY` (* 12.0 (`self.Ech`)) :`ScreenW` (* 12.0 (`self.Ech`)) :`ScreenH` (* 16.0 (`self.Ech`))
      :`TextureU` (/ (`KismetMathLibrary.Conv_IntToDouble` (`KismetMathLibrary.Divide_IntInt` (`self.Etoiles`) 10)) 10.0) :`TextureV` 0.0 :`TextureUWidth` 0.1 :`TextureVHeight` 1.0)
    (`self.DrawTexture` {tex("Fonds/chiffres")}
      :`ScreenX` (* 50.0 (`self.Ech`)) :`ScreenY` (* 12.0 (`self.Ech`)) :`ScreenW` (* 12.0 (`self.Ech`)) :`ScreenH` (* 16.0 (`self.Ech`))
      :`TextureU` (/ (`KismetMathLibrary.Conv_IntToDouble` (mod (`self.Etoiles`) 10)) 10.0) :`TextureV` 0.0 :`TextureUWidth` 0.1 :`TextureVHeight` 1.0))))
"""

GAUCHE = " ".join(touche(k) for k in ("Left", "Q", "A", "Gamepad_DPad_Left"))
DROITE = " ".join(touche(k) for k in ("Right", "D", "Gamepad_DPad_Right"))
SAUTE = " ".join(touche(k, "WasInputKeyJustPressed") for k in ("SpaceBar", "Up", "Z", "W", "Gamepad_FaceButton_Bottom"))
F = lambda n: tex("Sprites/F_" + n)
EMILIE = f"""
(event `self.ReceiveBeginPlay`
  (set `self.Joueur` (`GameplayStatics.GetPlayerController` 0))
  (set `self.Cam` (`GameplayStatics.GetActorOfClass` "/Script/Engine.CameraActor"))
  (set `self.CamZ` 180.0)
  (set `self.Tableau` -1))

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind _hud (cast `{G}/BP/BP_Hud` (`PlayerController.GetHUD` (`self.Joueur`))))
  (set `self.Sens` 0.0)
  ; Commandes, coupees pendant les cinematiques
  (if (not (`{G}/BP/BP_Hud.Cine` _hud))
    (if (or {GAUCHE} (< (`PlayerController.GetInputAnalogKeyState` (`self.Joueur`) (struct :`KeyName` "Gamepad_LeftX")) -0.4))
      (set `self.Sens` -1.0))
    (if (or {DROITE} (`{G}/BP/BP_Hud.Robot` _hud) (> (`PlayerController.GetInputAnalogKeyState` (`self.Joueur`) (struct :`KeyName` "Gamepad_LeftX")) 0.4))
      (set `self.Sens` 1.0))
    (bind _robotsaute (and (`{G}/BP/BP_Hud.Robot` _hud) (or (and (< (mod (`GameplayStatics.GetTimeSeconds`) 1.3) 0.05) (or (< (.x (`Actor.K2_GetActorLocation`)) 4380.0) (> (.x (`Actor.K2_GetActorLocation`)) 4640.0))) (and (> (.x (`Actor.K2_GetActorLocation`)) 4596.0) (< (.x (`Actor.K2_GetActorLocation`)) 4628.0)))))
    (if (or {SAUTE} _robotsaute)
      (`self.Jump`)))
  (`self.AddMovementInput` (1.0 0.0 0.0) (`self.Sens`))
  ; Sens du regard
  (if (!= (`self.Sens`) 0.0)
    (`SceneComponent.SetRelativeScale3D` (`self.Sprite`) (`KismetMathLibrary.MakeVector` (`self.Sens`) 1.0 1.0)))
  ; Choix de l'animation
  (bind _vit (`Actor.GetVelocity`))
  (if (`CharacterMovementComponent.IsFalling` (`self.CharacterMovement`))
    ; la pose suit la vitesse : elan, sommet, chute
    (`PaperFlipbookComponent.SetFlipbook` (`self.Sprite`) {F("saut")})
    (`PaperFlipbookComponent.Stop` (`self.Sprite`))
    (`PaperFlipbookComponent.SetPlaybackPosition` (`self.Sprite`) (* (`PaperFlipbookComponent.GetFlipbookLength` (`self.Sprite`)) (`KismetMathLibrary.FClamp` (/ (- 520.0 (.z _vit)) 1000.0) 0.0 0.98)) false)
  (elif (> (`KismetMathLibrary.Abs` (.x _vit)) 20.0)
    (`PaperFlipbookComponent.SetFlipbook` (`self.Sprite`) {F("course")})
    (`PaperFlipbookComponent.Play` (`self.Sprite`))
  (else
    (`PaperFlipbookComponent.SetFlipbook` (`self.Sprite`) {F("repos")})
    (`PaperFlipbookComponent.Play` (`self.Sprite`)))))
  ; Clignote apres un choc
  (set `self.Invul` (`KismetMathLibrary.FMax` (- (`self.Invul`) DeltaSeconds) 0.0))
  (`SceneComponent.SetVisibility` :`self` (`self.Sprite`) :`bNewVisibility` (or (<= (`self.Invul`) 0.0) (> (mod (`self.Invul`) 0.16) 0.08)))
  ; Camera qui suit en largeur et en hauteur, bornee au niveau, calee sur le pixel
  (bind _pos (`Actor.K2_GetActorLocation`))
  (bind _camx (`KismetMathLibrary.FClamp` (+ (.x _pos) 60.0) 320.0 (- (`self.FinNiveau`) 320.0)))
  (set `self.CamZ` (`KismetMathLibrary.FInterpTo` (`self.CamZ`) (`KismetMathLibrary.FClamp` (+ (.z _pos) 45.0) 180.0 375.0) DeltaSeconds 5.0))
  (`Actor.K2_SetActorLocation` :`self` (`self.Cam`) :`NewLocation` (`KismetMathLibrary.MakeVector` (/ (`KismetMathLibrary.Conv_IntToDouble` (`KismetMathLibrary.Round` (* _camx 3.0))) 3.0) 1000.0 (/ (`KismetMathLibrary.Conv_IntToDouble` (`KismetMathLibrary.Round` (* (`self.CamZ`) 3.0))) 3.0)))
  ; Journal de position du robot, toutes les demi-secondes
  (set `self.Trace` (- (`self.Trace`) DeltaSeconds))
  (if (and (`{G}/BP/BP_Hud.Robot` _hud) (< (`self.Trace`) 0.0))
    (set `self.Trace` 0.5)
    (`KismetSystemLibrary.PrintString` :`InString` (`KismetStringLibrary.Concat_StrStr` "ROBOT " (`KismetStringLibrary.Conv_VectorToString` _pos)) :`bPrintToScreen` false :`bPrintToLog` true))
  ; Point de reprise : l'entree de chaque tableau. Chute : retour au point de reprise, une etoile en moins
  (bind _tab (`KismetMathLibrary.FFloor` (/ (- (.x _pos) 30.0) 832.0)))
  (if (and (> _tab (`self.Tableau`)) (not (`CharacterMovementComponent.IsFalling` (`self.CharacterMovement`))))
    (set `self.Tableau` _tab)
    (set `self.Reprise` _pos))
  (if (< (.z _pos) 20.0)
    (`Actor.K2_SetActorLocation` (+ (`self.Reprise`) (`KismetMathLibrary.MakeVector` 0.0 0.0 30.0)) false true)
    (`MovementComponent.StopMovementImmediately` (`self.CharacterMovement`))
    (set `self.Invul` 1.4)
    (set `{G}/BP/BP_Hud.Etoiles` _hud (`KismetMathLibrary.Max` (- (`{G}/BP/BP_Hud.Etoiles` _hud) 1) 0))
    (`GameplayStatics.PlaySound2D` {tex("Sons/aie")}))
  (`PlayerController.SetViewTargetWithBlend` :`self` (`self.Joueur`) :`NewViewTarget` (`self.Cam`))
  ; Rencontre avec Boulon : seconde cinematique
  (if (and (> (.x _pos) (`self.XBoulon`)) (not (`self.BoulonVu`)))
    (set `self.BoulonVu` true)
    (`{G}/BP/BP_Hud.LanceCine` _hud 6 9)))

(event `self.OnJumped`
  (`GameplayStatics.PlaySound2D` {tex("Sons/saut")} :`VolumeMultiplier` 0.6))
"""

ETOILE = f"""
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind _e (`GameplayStatics.GetPlayerPawn` 0))
  (if (`KismetSystemLibrary.IsValid` _e)
    (bind _d (- (`Actor.K2_GetActorLocation` :`self` _e) (`Actor.K2_GetActorLocation`)))
    (if (and (< (`KismetMathLibrary.Abs` (.x _d)) 28.0) (< (`KismetMathLibrary.Abs` (- (.z _d) 12.0)) 54.0))
      (bind _hud (cast `{G}/BP/BP_Hud` (`PlayerController.GetHUD` (`GameplayStatics.GetPlayerController` 0))))
      (set `{G}/BP/BP_Hud.Etoiles` _hud (+ (`{G}/BP/BP_Hud.Etoiles` _hud) 1))
      (`GameplayStatics.PlaySound2D` {tex("Sons/etoile")} :`VolumeMultiplier` 0.7)
      (`Actor.K2_DestroyActor`))))
"""

SOLDAT = f"""
(event `self.ReceiveBeginPlay`
  (set `self.X0` (.x (`Actor.K2_GetActorLocation`)))
  (set `self.Z0` (.z (`Actor.K2_GetActorLocation`)))
  (set `self.Sens` -1.0))

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind _hud (cast `{G}/BP/BP_Hud` (`PlayerController.GetHUD` (`GameplayStatics.GetPlayerController` 0))))
  (bind _p (`Actor.K2_GetActorLocation`))
  (if (> (`self.Dodo`) 0.0)
    (set `self.Dodo` (- (`self.Dodo`) DeltaSeconds))
    (if (<= (`self.Dodo`) 0.0)
      (`Actor.K2_SetActorRotation` (struct :`Pitch` 0.0) false)
      (`Actor.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` (.x _p) (.y _p) (`self.Z0`)) false false))
  (elif (not (`{G}/BP/BP_Hud.Cine` _hud))
    (if (> (`KismetMathLibrary.Abs` (- (.x _p) (`self.X0`))) (`self.Portee`))
      (set `self.Sens` (select `bool` (> (.x _p) (`self.X0`)) :`true` -1.0 :`false` 1.0)))
    (`Actor.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` (+ (.x _p) (* (`self.Sens`) DeltaSeconds 45.0)) (.y _p) (.z _p)) false false)
    (`Actor.SetActorScale3D` (`KismetMathLibrary.MakeVector` (`self.Sens`) 1.0 1.0))
    ; Contact avec Emilie : saut sur la tete ou choc
    (bind _e (cast `{G}/BP/BP_Emilie` (`GameplayStatics.GetPlayerPawn` 0)))
    (bind _d (- (`Actor.K2_GetActorLocation` :`self` _e) _p))
    (if (and (< (`KismetMathLibrary.Abs` (.x _d)) 28.0) (< (.z _d) 114.0) (> (.z _d) -20.0))
      (if (and (> (.z _d) 76.0) (< (.z (`Actor.GetVelocity` :`self` _e)) 0.0))
        (set `self.Dodo` 4.0)
        (`Actor.K2_SetActorRotation` (struct :`Pitch` 90.0) false)
        (`Actor.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` (.x _p) (.y _p) (+ (`self.Z0`) 16.0)) false false)
        (`Character.LaunchCharacter` _e (0.0 0.0 430.0) false true)
        (`GameplayStatics.PlaySound2D` {tex("Sons/rebond")})
      (elif (<= (`{G}/BP/BP_Emilie.Invul` _e) 0.0)
        (set `{G}/BP/BP_Emilie.Invul` _e 1.4)
        (set `{G}/BP/BP_Hud.Etoiles` _hud (`KismetMathLibrary.Max` (- (`{G}/BP/BP_Hud.Etoiles` _hud) 1) 0))
        (`Character.LaunchCharacter` _e (`KismetMathLibrary.MakeVector` (select `bool` (> (.x _d) 0.0) :`true` 260.0 :`false` -260.0) 0.0 260.0) true true)
        (`GameplayStatics.PlaySound2D` {tex("Sons/aie")})))))))
"""

FOND = """
(event `self.ReceiveBeginPlay`
  (set `self.X0` (.x (`Actor.K2_GetActorLocation`)))
  (set `self.Zone` (`KismetMathLibrary.Round` (/ (- -300.0 (.y (`Actor.K2_GetActorLocation`))) 10.0))))

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind _c (`PlayerCameraManager.GetCameraLocation` (`GameplayStatics.GetPlayerCameraManager` 0)))
  (bind _p (`Actor.K2_GetActorLocation`))
  (`Actor.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` (+ (`self.X0`) (* (.x _c) 0.55)) (.y _p) (+ (.z _c) (* (- 277.0 (.z _c)) 0.6))) false false)
  (bind _ici (+ (select `bool` (> (.x _c) 2496.0) :`true` 1 :`false` 0) (select `bool` (> (.x _c) 4160.0) :`true` 1 :`false` 0)))
  (set `self.Alpha` (`KismetMathLibrary.FInterpTo_Constant` (`self.Alpha`) (select `bool` (== _ici (`self.Zone`)) :`true` 1.0 :`false` 0.0) DeltaSeconds 2.0))
  (`PaperSpriteComponent.SetSpriteColor` (`self.RenderComponent`) (`KismetMathLibrary.MakeColor` 1.0 1.0 1.0 (`self.Alpha`))))
"""

# objets de tout premier plan : defilent plus vite que le terrain
AVANT = """
(event `self.ReceiveBeginPlay`
  (set `self.X0` (.x (`Actor.K2_GetActorLocation`))))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind _c (`PlayerCameraManager.GetCameraLocation` (`GameplayStatics.GetPlayerCameraManager` 0)))
  (bind _p (`Actor.K2_GetActorLocation`))
  (`Actor.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` (- (`self.X0`) (* (- (.x _c) (`self.X0`)) 0.4)) (.y _p) (.z _p)) false false))
"""

# va-et-vient du petit train (l'image et le bloc solide suivent la meme horloge)
MOBILE = """
(event `self.ReceiveBeginPlay`
  (set `self.X0` (.x (`Actor.K2_GetActorLocation`))))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind _p (`Actor.K2_GetActorLocation`))
  (`Actor.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` (+ (`self.X0`) (* (`KismetMathLibrary.Sin` (* (`GameplayStatics.GetTimeSeconds`) 0.9)) 148.0)) (.y _p) (.z _p)) false false))
"""

TAMBOUR = f"""
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind _e (cast `Character` (`GameplayStatics.GetPlayerPawn` 0)))
  (if (`KismetSystemLibrary.IsValid` _e)
    (bind _d (- (`Actor.K2_GetActorLocation` :`self` _e) (`Actor.K2_GetActorLocation`)))
    (if (and (< (`KismetMathLibrary.Abs` (.x _d)) 40.0) (> (.z _d) 24.0) (< (.z _d) 76.0) (<= (.z (`Actor.GetVelocity` :`self` _e)) 1.0))
      (`Character.LaunchCharacter` _e (0.0 0.0 930.0) false true)
      (`GameplayStatics.PlaySound2D` {tex("Sons/rebond")}))))
"""

PLATEFORME = """
(event `self.ReceiveBeginPlay`
  (set `self.Dessus` (+ (.z (`Actor.K2_GetActorLocation`)) 6.0)))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind _e (`GameplayStatics.GetPlayerPawn` 0))
  (if (`KismetSystemLibrary.IsValid` _e)
    (bind _pieds (- (.z (`Actor.K2_GetActorLocation` :`self` _e)) 37.0))
    (`Actor.SetActorEnableCollision` (> _pieds (- (`self.Dessus`) 5.0)))))
"""


def construit():
    for d in (G, "/Game/Essai", "/Game/Essai3"):
        if EAL.does_directory_exist(d):
            EAL.delete_directory(d)
    importe("sprites", G + "/Images")
    importe("fonds", G + "/Fonds")
    importe("cine", G + "/Cine")
    importe("sons", G + "/Sons")
    unreal.load_asset(G + "/Sons/musique").set_editor_property("looping", True)
    EAL.save_asset(G + "/Sons/musique")
    for n, i in infos["sprites"].items():
        sprite(n, f"{G}/Images/{n}", i["w"], i["h"], i["px"], dessous=i.get("dessous", 0))
    if "soldat" not in infos["anime"]:
        anim("soldat", ["soldat_marche"], 1)
    for n, ips in (("course", 24), ("repos", 10), ("saut", 20), ("soldat", 14)):
        if n not in infos["anime"]:
            continue
        anim(n, [f"anim_{n}_{k:02d}" for k in range(infos["anime"][n]["n"])], ips)
    anim("etoile", [f"etoile_{i}" for i in range(4)], 8)
    note("images et animations ok")

    OBJ = "Object Reference"
    blueprint("BP_Hud", unreal.HUD, [("Joueur", "PlayerController " + OBJ), ("Robot", "Boolean"), ("Cine", "Boolean"),
                                     ("Plan", "Integer"), ("DernierPlan", "Integer"), ("Temps", "Float"), ("Ech", "Float"),
                                     ("Etoiles", "Integer"), ("Photo", "Float"), ("VoixEnCours", "AudioComponent " + OBJ),
                                     ("Voix", "Array of SoundBase " + OBJ), ("Images", "Array of Texture2D " + OBJ),
                                     ("Durees", "Array of Float")])
    blueprint("BP_Emilie", unreal.PaperCharacter, [("Joueur", "PlayerController " + OBJ), ("Cam", "Actor " + OBJ),
                                                   ("Sens", "Float"), ("Invul", "Float"), ("FinNiveau", "Float"),
                                                   ("XBoulon", "Float"), ("BoulonVu", "Boolean"), ("CamZ", "Float"),
                                                   ("Tableau", "Integer"), ("Reprise", "Vector"), ("Trace", "Float")])
    blueprint("BP_Etoile", unreal.PaperFlipbookActor)
    blueprint("BP_Soldat", unreal.PaperFlipbookActor, [("X0", "Float"), ("Sens", "Float"), ("Portee", "Float"), ("Dodo", "Float"), ("Z0", "Float")])
    blueprint("BP_Fond", unreal.PaperSpriteActor, [("X0", "Float"), ("Zone", "Integer"), ("Alpha", "Float")])
    blueprint("BP_Avant", unreal.PaperSpriteActor, [("X0", "Float")])
    blueprint("BP_TrainImage", unreal.PaperSpriteActor, [("X0", "Float")])
    blueprint("BP_TrainBloc", unreal.StaticMeshActor, [("X0", "Float")])
    blueprint("BP_Tambour", unreal.PaperSpriteActor)
    blueprint("BP_Plateforme", unreal.StaticMeshActor, [("Dessus", "Float")])
    blueprint("BP_Mode", unreal.GameModeBase)
    erreurs = 0
    for n, dsl in (("BP_Hud", HUD), ("BP_Emilie", EMILIE), ("BP_Etoile", ETOILE), ("BP_Soldat", SOLDAT),
                   ("BP_Fond", FOND), ("BP_Plateforme", PLATEFORME), ("BP_Avant", AVANT),
                   ("BP_TrainImage", MOBILE), ("BP_TrainBloc", MOBILE), ("BP_Tambour", TAMBOUR)):
        try:
            ecrit(n, dsl)
        except Exception:
            erreurs += 1
            note(traceback.format_exc()[-700:])
    if erreurs:
        raise RuntimeError(f"{erreurs} Blueprint(s) refuses")
    reglages()
    niveau()


def bp(n):
    return unreal.load_asset(f"{G}/BP/{n}")


def classe(n):
    return unreal.load_object(None, f"{G}/BP/{n}.{n}_C")


def reglages():
    c = infos["cine"]
    defaut(bp("BP_Hud"), Voix=[unreal.load_asset(f"{G}/Sons/voix_{p['n']:02d}") for p in c],
           Images=[unreal.load_asset(f"{G}/Cine/plan_{p['n']:02d}") for p in c] + [unreal.load_asset(G + "/Cine/fin")],
           Durees=[p["dur"] for p in c] + [9999.0])
    e = bp("BP_Emilie"); o = BT.get_default_object(e)
    o.get_editor_property("capsule_component").set_capsule_size(12, 37)
    m = o.get_editor_property("character_movement")
    for k, v in dict(max_walk_speed=215.0, jump_z_velocity=575.0, gravity_scale=1.55, air_control=0.9, max_acceleration=1500.0,
                     braking_deceleration_walking=1500.0, max_step_height=8.0, constrain_to_plane=True,
                     plane_constraint_normal=unreal.Vector(0, 1, 0)).items():
        m.set_editor_property(k, v)
    s = o.get_editor_property("sprite")
    s.set_editor_property("source_flipbook", unreal.load_asset(G + "/Sprites/F_repos"))
    s.set_editor_property("relative_location", unreal.Vector(0, 0, -39))
    defaut(e, FinNiveau=float(len(infos["tableaux"]) * infos["taille"][0]), XBoulon=5520.0, use_controller_rotation_yaw=False)
    defaut(bp("BP_Soldat"), Portee=90.0)
    for n in ("BP_Etoile", "BP_Soldat", "BP_Fond", "BP_Plateforme", "BP_Avant", "BP_TrainImage", "BP_TrainBloc", "BP_Tambour"):
        t = BT.get_default_object(bp(n)).get_editor_property("primary_actor_tick")
        note("tick", n, "au depart :", t.get_editor_property("start_with_tick_enabled"))
        t.set_editor_property("start_with_tick_enabled", True)
        defaut(bp(n), primary_actor_tick=t)
    defaut(bp("BP_Mode"), default_pawn_class=classe("BP_Emilie"), hud_class=classe("BP_Hud"))


def niveau():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if EAL.does_asset_exist("/Game/Niveau1"):
        EAL.delete_asset("/Game/Niveau1")
    note("niveau cree", les.new_level("/Game/Niveau1"))
    cube = unreal.load_asset("/Engine/BasicShapes/Cube")

    def pose(cls, x, z, y=0.0):
        return acts.spawn_actor_from_class(cls, unreal.Vector(x, y, z))

    def image(nom, x, z, y=-20.0):
        a = pose(unreal.PaperSpriteActor, x, z, y)
        a.render_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        a.render_component.set_sprite(unreal.load_asset(f"{G}/Sprites/S_{nom}"))
        return a

    def bloc(x, z, l, h, cls=unreal.StaticMeshActor):
        a = pose(cls, x, z - h / 2)
        a.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        a.static_mesh_component.set_static_mesh(cube)
        a.set_actor_scale3d(unreal.Vector(l / 100, 2, h / 100))
        a.set_actor_hidden_in_game(True)
        return a

    def incline(xa, za, xb, zb, ep=40.0):
        # dalle dont le dessus passe par les deux points
        lg, an = math.hypot(xb - xa, zb - za), math.atan2(zb - za, xb - xa)
        a = bloc((xa + xb) / 2 + math.sin(an) * ep / 2, (za + zb) / 2 - math.cos(an) * ep / 2 + ep / 2, lg, ep)
        a.set_actor_rotation(unreal.Rotator(roll=0, pitch=math.degrees(an), yaw=0), False)

    def anime(cls, nom, x, z, y):
        a = pose(classe(cls), x, z, y)
        a.render_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        a.render_component.set_sprite(unreal.load_asset(f"{G}/Sprites/S_{nom}"))
        return a

    LT = infos["taille"][0]
    for i, (nom, t) in enumerate(infos["tableaux"].items()):
        X = i * LT
        image(nom, X + LT / 2, 0, -10)
        for (xa, za), (xb, zb) in zip(t["sol"], t["sol"][1:]):
            if xa == xb:
                bas, haut = sorted((za, zb)); cote = 6 if zb > za else -6
                bloc(X + xa + cote, haut, 12, haut - bas)
            elif za or zb:
                incline(X + xa, za, X + xb, zb)
        for x0, x1, z in t["plats"]:
            bloc(X + (x0 + x1) / 2, z, x1 - x0, 12, classe("BP_Plateforme"))
        if i:
            image(("tronc_a", "tronc_b")[i % 2], X, -100, 40)
    fin = LT * len(infos["tableaux"])
    bloc(-15, 1000, 30, 1100); bloc(fin + 15, 1000, 30, 1100)

    # train sur ses rails d'etoiles au-dessus de la fosse, tambours pour remonter
    T2, T3, T4, T5, T6, T7 = (LT * k for k in range(1, 7))
    image("rails", T3 + 425, 252, -12)
    anime("BP_TrainImage", "train", T3 + 425, 260, -5)
    bloc(T3 + 425, 300, 122, 34, classe("BP_TrainBloc"))
    for x, z in ((T3 + 608, 60), (T5 + 585, 60)):
        anime("BP_Tambour", "tambour", x, z, -4)
    # tout premier plan, au bas de l'ecran
    for n, x, z in (("av_cubes", 480, -20), ("av_ours", T2 + 60, -60), ("av_caisse", T4 + 560, -70), ("av_lapin", T5 + 330, -70),
                    ("av_cubes", T6 + 700, -30), ("av_ours", T7 + 90, -40)):
        anime("BP_Avant", n, x, z, 60)
    for x, z in ((180, 250), (405, 300), (450, 210), (620, 383), (670, 383), (720, 160), (T2 + 105, 253), (T2 + 270, 232), (T2 + 330, 275),
                 (T2 + 620, 430), (T2 + 680, 430), (T3 + 105, 430), (T3 + 330, 350), (T3 + 425, 350), (T3 + 520, 350), (T3 + 420, 100),
                 (T3 + 480, 100), (T3 + 590, 200), (T4 + 235, 262), (T4 + 470, 273), (T4 + 680, 190), (T4 + 720, 283), (T5 + 125, 190),
                 (T5 + 310, 276), (T5 + 495, 338), (T5 + 580, 203), (T6 + 120, 253), (T6 + 430, 240), (T6 + 505, 275), (T6 + 580, 240),
                 (T6 + 700, 321), (T6 + 760, 321), (T7 + 85, 323), (T7 + 245, 305), (T7 + 430, 370), (T7 + 480, 370)):
        a = pose(classe("BP_Etoile"), x, z - 12, 5)
        a.render_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        a.render_component.set_flipbook(unreal.load_asset(G + "/Sprites/F_etoile"))
    for x, z in ((712, 120), (T2 + 640, 300), (T3 + 450, 60), (T4 + 690, 60), (T5 + 105, 60), (T6 + 720, 190)):
        a = pose(classe("BP_Soldat"), x, z, 3)
        a.render_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        a.render_component.set_flipbook(unreal.load_asset(G + "/Sprites/F_soldat"))
    image("lapin", 285, 120, -5); image("ours", T2 + 790, 300, -8); image("licorne", T3 + 745, 392, -8)
    image("boulon_bras", T7 + 660, 330, -3)

    cam = pose(unreal.CameraActor, 320, 180, 1000)
    cam.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=-90), False)
    c = cam.camera_component
    c.set_editor_property("projection_mode", unreal.CameraProjectionMode.ORTHOGRAPHIC)
    c.set_editor_property("ortho_width", 640.0)
    c.set_editor_property("aspect_ratio", 16 / 9)
    c.set_editor_property("constrain_aspect_ratio", True)
    c.set_editor_property("auto_calculate_ortho_planes", False)
    c.set_editor_property("ortho_near_clip_plane", 0.0)
    c.set_editor_property("ortho_far_clip_plane", 3000.0)
    pose(unreal.PlayerStart, 55, 216)
    note("niveau enregistre", les.save_current_level(), len(acts.get_all_level_actors()), "acteurs")


try:
    construit()
    note("CONSTRUCTION FINIE")
except Exception:
    note("ECHEC", traceback.format_exc())
open(JOURNAL, "w", encoding="utf-8").write("\n".join(lignes))
