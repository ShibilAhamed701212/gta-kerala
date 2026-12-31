using UnrealBuildTool;

public class KeralaGameTarget : TargetRules
{
	public KeralaGameTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("KeralaGame");
	}
}
