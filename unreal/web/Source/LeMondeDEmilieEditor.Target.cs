using UnrealBuildTool;
public class LeMondeDEmilieEditorTarget : TargetRules
{
	public LeMondeDEmilieEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("LeMondeDEmilie");
	}
}
