using UnrealBuildTool;

public class KeralaGameEditorTarget : TargetRules
{
	public KeralaGameEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("KeralaGame");
	}
}
