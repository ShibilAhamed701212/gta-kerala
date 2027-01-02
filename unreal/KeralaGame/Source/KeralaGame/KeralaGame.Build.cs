using UnrealBuildTool;

public class KeralaGame : ModuleRules
{
	public KeralaGame(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput" });
		PrivateDependencyModuleNames.AddRange(new string[] { "ImageWrapper", "Json", "Networking", "ProceduralMeshComponent", "RHI", "RenderCore", "Slate", "SlateCore", "Sockets" });
	}
}
