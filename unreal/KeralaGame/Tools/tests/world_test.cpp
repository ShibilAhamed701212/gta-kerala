// Builds the whole world with the game's own code and checks it, without Unreal.
//
//     python3 world_dump.py /tmp/world
//     g++ -std=c++20 -O2 -Wall -Wextra -o /tmp/world_test world_test.cpp && /tmp/world_test /tmp/world
//
// With a viewpoint (x y) and a file name at the end, it also saves the shapes seen from there, to draw in another program.

#include "../../Source/KeralaGame/KGWorldModel.h"

#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <random>
#include <string>

using namespace KGWorld;

static int Failures = 0;
static void Expect(const char* What, bool bGood, double Value = 0)
{
	Failures += !bGood;
	std::printf("  %-4s %-62s %g\n", bGood ? "ok" : "BAD", What, Value);
}

static std::vector<char> Read(const std::string& Path)
{
	std::ifstream File(Path, std::ios::binary);
	return {std::istreambuf_iterator<char>(File), {}};
}

struct FNamedRoad : FRoad { std::string Id; };

int main(int Count, char** Args)
{
	const std::string Folder = Args[1];
	const std::vector<char> H = Read(Folder + "/ground.raw"), W = Read(Folder + "/water.raw"), K = Read(Folder + "/kind.raw");
	FGround Ground;
	std::vector<FNamedRoad> Roads;
	std::vector<FGrowth> Rules;
	{
		std::ifstream Text(Folder + "/world.txt");
		size_t RoadCount = 0, RuleCount = 0;
		Text >> Ground.Width >> Ground.Height >> Ground.Cell >> RoadCount;
		Roads.resize(RoadCount);
		for (FNamedRoad& Road : Roads)
		{
			size_t Points = 0, Spans = 0;
			Text >> Road.Id >> Road.Width >> Points >> Spans;
			Road.Points.resize(Points);
			Road.Spans.resize(Spans);
			for (FSpan& Span : Road.Spans) { int Type; Text >> Type >> Span.From >> Span.To; Span.Type = static_cast<ESpan>(Type); }
			for (FVec& P : Road.Points) Text >> P.X >> P.Y >> P.Z;
		}
		Text >> RuleCount;
		Rules.resize(RuleCount);
		for (FGrowth& R : Rules) Text >> R.Ground >> R.Tree >> R.PerHectare >> R.From >> R.To >> R.Rows >> R.InRow >> R.Within;
	}
	Ground.Heights = reinterpret_cast<const std::uint16_t*>(H.data());
	Ground.Waters = reinterpret_cast<const std::uint16_t*>(W.data());
	Ground.Kinds = reinterpret_cast<const std::uint8_t*>(K.data());
	const double SizeX = (Ground.Width - 1) * Ground.Cell, SizeY = (Ground.Height - 1) * Ground.Cell;
	std::mt19937 Random(7);
	std::uniform_real_distribution<double> Any(0, 1);

	std::puts("ground");
	{
		bool bOnce = true, bNear = true;
		size_t Most = 0;
		for (int Try = 0; Try < 40; ++Try)
		{
			std::vector<FVec> Viewers;
			for (int I = 0; I <= Try % 4; ++I) Viewers.push_back({Any(Random) * SizeX, Any(Random) * SizeY, 0});
			std::vector<FPatch> Patches;
			SelectPatches(Ground, Viewers, Patches);
			Most = std::max(Most, Patches.size());
			for (int I = 0; I < 200; ++I)
			{
				const double X = Any(Random) * SizeX, Y = Any(Random) * SizeY;
				int Covers = 0;
				for (const FPatch& P : Patches)
				{
					const double S = P.Size(Ground);
					Covers += std::floor(X / S) == P.X && std::floor(Y / S) == P.Y;
				}
				bOnce &= Covers == 1;
			}
			for (const FVec& V : Viewers) for (const FPatch& P : Patches) bNear &= P.Level == 0 || PatchDistance(Ground, P, V) > 100;
		}
		Expect("every place is covered exactly once", bOnce);
		Expect("the finest ground is under and 100 m around each player", bNear);
		Expect("patches for up to 4 players", Most < 900, static_cast<double>(Most));

		bool bUp = true, bSame = true;
		size_t Triangles = 0;
		const auto Start = std::chrono::steady_clock::now();
		for (int Try = 0; Try < 300; ++Try)
		{
			FPatch P{Try % 5, 0, 0};
			P.X = static_cast<int>(Any(Random) * SizeX / P.Size(Ground));
			P.Y = static_cast<int>(Any(Random) * SizeY / P.Size(Ground));
			for (const FSurface& S : BuildPatch(Ground, P))
			{
				Triangles += S.Corners.size() / 3;
				for (size_t I = 0; I < S.Corners.size(); I += 3)
				{
					const FVec A = S.Points[S.Corners[I]], B = S.Points[S.Corners[I + 1]], C = S.Points[S.Corners[I + 2]];
					// A skirt seen from above has no width.
					bUp &= Cross(B - A, C - A).Z <= 1e-9;
				}
				if (P.Level == 0 && S.Kind < Water)
				{
					const double Size = P.Size(Ground);
					for (const FVec& Q : S.Points)
					{
						const double Z = Ground.HeightAt(P.X * Size + Q.X, P.Y * Size + Q.Y);
						bSame &= std::abs(Z - Q.Z) < 1e-6 || std::abs(Z - Q.Z - 3.0) < 1e-6;
					}
				}
			}
		}
		const double Spent = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - Start).count();
		Expect("all ground faces up", bUp);
		Expect("things placed by height stand on the ground that is drawn", bSame);
		Expect("time to build one patch, ms", Spent / 300 < 10, Spent / 300);
		Expect("triangles in one patch", Triangles / 300 < 20000, static_cast<double>(Triangles / 300));
	}

	std::puts("roads");
	{
		double Over = -1e9, Wet = -1e9, Gap = 0, Steep = 0, Blocked = 0, Clear = 1e9;
		for (const FNamedRoad& Road : Roads)
		{
			for (int I = 0; I + 1 < static_cast<int>(Road.Points.size()); ++I)
			{
				const FVec A = Road.Points[I], D = Road.Points[I + 1] - A;
				const double Length = std::hypot(D.X, D.Y);
				Gap = std::max(Gap, Length);
				Steep = std::max(Steep, std::abs(D.Z) / Length);
				const FSpan* In = nullptr;
				for (const FSpan& S : Road.Spans) if (I >= S.From - 1 && I <= S.To) In = &S;
				for (double T = 0; T < 1; T += 0.2) for (double U = -1; U <= 1; U += 0.125)
				{
					const FVec P = A + D * T + FVec{-D.Y, D.X, 0} * (U * Road.Width / 2 / Length);
					const double Rise = Ground.HeightAt(P.X, P.Y) - P.Z;
					double Level = 0;
					if (!In)
					{
						Over = std::max(Over, Rise);
						if (Ground.WaterPoint(static_cast<int>(P.X / 2), static_cast<int>(P.Y / 2), Level)) Wet = std::max(Wet, Level - P.Z);
					}
					else if (In->Type == ESpan::Tunnel) Blocked += Rise > 0.05 && Rise < 5.0 && Ground.KindAt(P.X, P.Y) != Hole;
					else if (I > In->From + 4 && I < In->To - 4 && Ground.WaterPoint(static_cast<int>(P.X / 2), static_cast<int>(P.Y / 2), Level)) Clear = std::min(Clear, P.Z - 1.1 - Level);
				}
			}
		}
		Expect("no ground sticks up through a road, m", Over < 0, Over);
		Expect("no road is under water, m", Wet < 0, Wet);
		Expect("bridges are clear of the water, m", Clear > 0.5, Clear);
		Expect("nothing blocks the tunnel", Blocked == 0, Blocked);
		Expect("longest step between road points, m", Gap < 16, Gap);
		Expect("steepest road, %", Steep < 0.205, Steep * 100);
	}

	std::puts("footpaths");
	{
		std::vector<FRoad> All(Roads.begin(), Roads.end());
		const auto Start = std::chrono::steady_clock::now();
		MarkFootpaths(Ground, All);
		const double Spent = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - Start).count();
		double Length = 0, Over = -1e9;
		bool bCoords = true;
		for (size_t R = 0; R < All.size(); ++R)
		{
			const FRoad& Road = All[R];
			for (size_t I = 0; I + 1 < Road.Points.size() && !Road.Paths.empty(); ++I)
			{
				const FVec A = Road.Points[I], D = Road.Points[I + 1] - A;
				const double Long = std::hypot(D.X, D.Y);
				for (const int Side : {1, 2}) if (Road.Paths[I] & Side)
				{
					Length += Long;
					for (const double T : {0.0, 0.5}) for (const double Out : {0.1, 0.8, 1.4})
					{
						const FVec P = A + D * T + FVec{-D.Y, D.X, 0} * ((Side == 1 ? -1.0 : 1.0) * (Road.Width / 2 + Out) / Long);
						Over = std::max(Over, Ground.HeightAt(P.X, P.Y) - P.Z - 0.14);
					}
				}
			}
			for (const FSurface& S : BuildRoad(Ground, Road, 0, static_cast<int>(Road.Points.size()) - 1, Road.Points[0]))
			{
				bCoords &= S.Coords.empty() || S.Coords.size() == S.Points.size();
				for (size_t I = 0; I < S.Coords.size() && S.Kind == Tar; ++I)
				{
					// Every point of the top lies as far from the middle as its coordinates say.
					bCoords &= std::abs(S.Coords[I].X) <= Road.Width / 2 + 1e-9 && S.Coords[I].Y < 106.0;
				}
			}
		}
		Expect("footpaths, km", Length > 3000, Length / 1000);
		Expect("no ground sticks up through a footpath, m", Over < 0, Over);
		Expect("road coordinates are complete", bCoords);
		Expect("time to place them, ms", Spent < 1000, Spent);
	}

	std::puts("trees");
	{
		size_t Trees = 0;
		int Bad = 0;
		bool bSame = true;
		for (int Try = 0; Try < 4000; ++Try)
		{
			const int X = static_cast<int>(Any(Random) * SizeX / TreeCell), Y = static_cast<int>(Any(Random) * SizeY / TreeCell);
			std::vector<FTree> A, B;
			ScatterTrees(Ground, Rules, X, Y, Try % 4 == 3, A);
			ScatterTrees(Ground, Rules, X, Y, Try % 4 == 3, B);
			Trees += Try % 4 == 3 ? 0 : A.size();
			bSame &= A.size() == B.size();
			for (size_t I = 0; I < A.size(); ++I)
			{
				bSame &= A[I].Place.X == B[I].Place.X && A[I].Scale == B[I].Scale;
				const int Kind = Ground.KindAt(A[I].Place.X, A[I].Place.Y);
				Bad += Ground.IsBare(A[I].Place.X, A[I].Place.Y) || Kind == Verge || Kind == Sea || Kind == InlandWater || Ground.DepthAt(A[I].Place.X, A[I].Place.Y) > 0;
			}
		}
		Expect("the same trees every time", bSame);
		Expect("no tree on a road, by a house or in water", Bad == 0, Bad);
		Expect("trees in the whole map, millions", Trees > 0, Trees / 3000.0 * SizeX * SizeY / (TreeCell * TreeCell) / 1e6);
	}

	if (Count >= 5)
	{
		const FVec Eye{std::atof(Args[2]), std::atof(Args[3]), 0};
		std::ofstream File(Args[4], std::ios::binary);
		auto Number = [&File](auto V) { const float F = static_cast<float>(V); File.write(reinterpret_cast<const char*>(&F), 4); };
		// Each record: kind, count of numbers, then the numbers. Points are measured from the viewpoint.
		auto Save = [&](const std::vector<FSurface>& Surfaces, const FVec& Corner)
		{
			for (const FSurface& S : Surfaces)
			{
				Number(S.Kind);
				Number(S.Corners.size() * 6);
				for (const int I : S.Corners)
				{
					const FVec P = S.Points[I] + Corner - Eye;
					for (const double V : {P.X, P.Y, P.Z, S.Normals[I].X, S.Normals[I].Y, S.Normals[I].Z}) Number(V);
				}
			}
		};
		std::vector<FPatch> Patches;
		SelectPatches(Ground, {Eye}, Patches);
		for (const FPatch& P : Patches) Save(BuildPatch(Ground, P), {P.X * P.Size(Ground), P.Y * P.Size(Ground), 0});
		for (const FNamedRoad& R : Roads) Save(BuildRoad(Ground, R, 0, static_cast<int>(R.Points.size()) - 1, Eye), Eye);
		std::vector<FTree> Trees;
		const int CX = static_cast<int>(Eye.X / TreeCell), CY = static_cast<int>(Eye.Y / TreeCell);
		for (int Y = CY - 14; Y <= CY + 14; ++Y) for (int X = CX - 14; X <= CX + 14; ++X)
		{
			std::vector<FTree> Cell;
			ScatterTrees(Ground, Rules, X, Y, false, Cell);
			if (std::abs(X - CX) < 2 && std::abs(Y - CY) < 2) ScatterTrees(Ground, Rules, X, Y, true, Cell);
			const bool bFar = std::abs(X - CX) > 5 || std::abs(Y - CY) > 5;
			for (const FTree& T : Cell) if (!bFar || T.Rank < 0.35) Trees.push_back(T);
		}
		Number(-1);
		Number(Trees.size() * 6);
		for (const FTree& T : Trees) for (const double V : {double(T.Tree), T.Place.X - Eye.X, T.Place.Y - Eye.Y, T.Place.Z, T.Scale, T.Turn}) Number(V);
	}
	std::printf(Failures ? "%d checks failed\n" : "All checks passed\n", Failures);
	return Failures != 0;
}
