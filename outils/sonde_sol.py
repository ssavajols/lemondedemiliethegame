import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/Niveau1")
L = []
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    p = a.get_actor_location()
    if p.x > 900 and not isinstance(a, unreal.PlayerStart):
        continue
    if isinstance(a, (unreal.StaticMeshActor, unreal.PlayerStart)):
        r, s = a.get_actor_rotation(), a.get_actor_scale3d()
        c = a.static_mesh_component.get_collision_profile_name() if isinstance(a, unreal.StaticMeshActor) else ""
        L.append(f"{a.get_class().get_name():18s} x{p.x:7.1f} y{p.y:6.1f} z{p.z:7.1f}  larg {s.x * 100:6.1f} ep {s.z * 100:6.1f} pitch {r.pitch:6.1f} roll {r.roll:.1f} yaw {r.yaw:.1f} {c}")
e = unreal.BlueprintToolset.get_default_object(unreal.load_asset("/Game/Jeu/BP/BP_Emilie"))
L.append(f"emilie Tableau {e.get_editor_property('Tableau')} Reprise {e.get_editor_property('Reprise')}")
open(r".\Outils\sonde\sol.txt", "w").write("\n".join(L))
