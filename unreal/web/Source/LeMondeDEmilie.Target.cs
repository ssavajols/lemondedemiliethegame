using UnrealBuildTool;
public class LeMondeDEmilieTarget : TargetRules
{
	public LeMondeDEmilieTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("LeMondeDEmilie");
	}
}
