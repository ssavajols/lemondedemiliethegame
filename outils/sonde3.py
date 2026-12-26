# Verifie les references de noeuds et les classes utiles avant d'ecrire le jeu.
import json

import unreal

J = []
A = "/Game/Essai/BP_Essai.BP_Essai"
D = "BlueprintToolsets.BlueprintDslToolset"


def outil(nom, **a):
    r = unreal.ToolsetRegistry.execute_tool(D, nom, json.dumps(a))
    if r.error:
        return "ERREUR " + r.error[:600]
    return json.loads(r.value)["returnValue"]


A = "/Game/Essai3/BP_Essai.BP_Essai"
essai = unreal.BlueprintToolset.create("/Game/Essai3", "BP_Essai", unreal.PaperCharacter)
hud = unreal.BlueprintToolset.create("/Game/Essai3", "BP_HudEssai", unreal.HUD)
for q in ("Set Flipbook", "IsInputKeyDown", "WasInputKeyJustPressed", "PlaySound2D", "Launch Character",
          "Set View Target", "GetAllActorsOfClass", "OpenLevel", "SpawnActor"):
    J.append(f"### {q}\n" + outil("FindNodeReferences", AssetPath=A, Query=q)[:1300])
for q in ("Draw Texture", "Draw Text", "Draw Rect", "ReceiveDrawHUD"):
    J.append(f"### HUD {q}\n" + outil("FindNodeReferences", AssetPath="/Game/Essai3/BP_HudEssai.BP_HudEssai", Query=q)[:900])
for t in ("PaperFlipbookComponent.SetFlipbook", "PlayerController.IsInputKeyDown", "GameplayStatics.PlaySound2D",
          "GameplayStatics.SpawnSound2D", "Character.LaunchCharacter", "SceneComponent.K2_SetWorldLocation",
          "SceneComponent.SetRelativeScale3D", "Actor.K2_SetActorLocation", "GameplayStatics.GetActorOfClass",
          "KismetMathLibrary.SelectFloat", "Pawn.AddMovementInput", "|MakeArray"):
    J.append(f"### S {t}\n" + outil("Schema", AssetPath=A, NodeType=t))
for t in ("HUD.DrawTexture", "HUD.DrawRect", "HUD.DrawText"):
    J.append(f"### S {t}\n" + outil("Schema", AssetPath="/Game/Essai3/BP_HudEssai.BP_HudEssai", NodeType=t))
for c in ("SubobjectDataSubsystem", "SubobjectDataBlueprintFunctionLibrary", "AddNewSubobjectParams", "SubobjectDataHandle"):
    k = getattr(unreal, c, None)
    J.append(f"### PY {c}\n" + ("ABSENT" if k is None else "\n".join(m for m in dir(k) if not m.startswith("_"))[:1500]))
cdo = unreal.BlueprintToolset.get_default_object(essai)
for p in ("sprite", "capsule_component", "character_movement"):
    try:
        J.append(f"cdo.{p} = {cdo.get_editor_property(p)}")
    except Exception as e:
        J.append(f"cdo.{p} : {e}")
open(r".\Outils\sonde\sonde3.txt", "w", encoding="utf-8").write("\n".join(J))
