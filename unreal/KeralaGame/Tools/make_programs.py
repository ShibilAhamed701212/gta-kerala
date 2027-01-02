"""The start of the surface programs that make_materials.py and weather.py put into Unreal's materials."""

# Every program starts with these. P is the place in the world in metres, Up the direction the surface faces.
START = """
struct FTools
{
	float Hash(float2 A) { float3 B = frac(float3(A.xyx) * 0.1031); B += dot(B, B.yzx + 33.33); return frac((B.x + B.y) * B.z); }
	float Noise(float2 A)
	{
		float2 I = floor(A), F = frac(A);
		F = F * F * (3.0 - 2.0 * F);
		return lerp(lerp(Hash(I), Hash(I + float2(1, 0)), F.x), lerp(Hash(I + float2(0, 1)), Hash(I + float2(1, 1)), F.x), F.y);
	}
	float Cloud(float2 A) { return Noise(A) * 0.5 + Noise(A * 2.13 + 17.1) * 0.27 + Noise(A * 4.31 + 5.7) * 0.15 + Noise(A * 9.1 + 31.3) * 0.08; }
	float Grey(float3 C) { return dot(C, float3(0.3, 0.59, 0.11)); }
} T;
float3 P = Place / 100.0;
float2 Q = P.xy;
"""
