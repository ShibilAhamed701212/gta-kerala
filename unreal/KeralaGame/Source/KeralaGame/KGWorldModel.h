// The shape of the world: hills, water, roads, bridges, the tunnel and where trees stand. There is no
// Unreal code in it, so Tools/tests/world_test.cpp can build and check the same shapes without Unreal.
// Everything is in metres on the map: x east, y south, z up. Unreal's top view is the same way round.
#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

namespace KGWorld
{
	struct FVec
	{
		double X = 0.0;
		double Y = 0.0;
		double Z = 0.0;

		FVec operator+(const FVec& B) const { return {X + B.X, Y + B.Y, Z + B.Z}; }
		FVec operator-(const FVec& B) const { return {X - B.X, Y - B.Y, Z - B.Z}; }
		FVec operator*(double S) const { return {X * S, Y * S, Z * S}; }
	};

	inline FVec Cross(const FVec& A, const FVec& B)
	{
		return {A.Y * B.Z - A.Z * B.Y, A.Z * B.X - A.X * B.Z, A.X * B.Y - A.Y * B.X};
	}

	inline double Dot(const FVec& A, const FVec& B)
	{
		return A.X * B.X + A.Y * B.Y + A.Z * B.Z;
	}

	inline FVec Unit(const FVec& A)
	{
		const double Length = std::sqrt(Dot(A, A));
		return Length > 1e-12 ? A * (1.0 / Length) : FVec{0.0, 0.0, 1.0};
	}

	/** What a surface is made of. The first eleven are the ground kinds that Tools/build_world.py writes. */
	enum EKind : int
	{
		Sea, Beach, Coconut, Town, Rubber, Paddy, InlandWater, Tea, Forest, Homestead, Verge,
		Water, Tar, Paint, Concrete, KindCount,
		Hole = 255
	};

	/** One piece of surface in one colour. */
	struct FSurface
	{
		int Kind = 0;
		std::vector<FVec> Points;
		std::vector<FVec> Normals;
		std::vector<int> Corners;       // three for each triangle

		/** A flat four-sided face, given in order round its edge. It is turned to be seen from the side Out points to. */
		void AddFace(FVec A, FVec B, FVec C, FVec D, const FVec& Out)
		{
			FVec Normal = Unit(Cross(C - A, D - B));
			if (Dot(Normal, Out) < 0.0)
			{
				Normal = Normal * -1.0;
				std::swap(B, D);
			}
			const int First = static_cast<int>(Points.size());
			for (const FVec& P : {A, B, C, D})
			{
				Points.push_back(P);
				Normals.push_back(Normal);
			}
			// Unreal shows the side from which the corners run clockwise.
			for (const int I : {0, 2, 1, 0, 3, 2})
			{
				Corners.push_back(First + I);
			}
		}
	};

	// ---------------------------------------------------------------- the ground

	/** The three pictures made by Tools/build_world.py. They belong to someone else and must outlive this. */
	struct FGround
	{
		int Width = 0;
		int Height = 0;
		double Cell = 2.0;
		const std::uint16_t* Heights = nullptr;
		const std::uint16_t* Waters = nullptr;
		const std::uint8_t* Kinds = nullptr;

		int Index(int I, int J) const
		{
			return std::clamp(J, 0, Height - 1) * Width + std::clamp(I, 0, Width - 1);
		}

		double Point(int I, int J) const { return (Heights[Index(I, J)] - 32768) / 64.0; }

		/** Returns false where there is no water near. */
		bool WaterPoint(int I, int J, double& Out) const
		{
			const std::uint16_t Value = Waters[Index(I, J)];
			Out = (Value - 32768) / 64.0;
			return Value != 0;
		}

		/** The kind of ground in one square. The picture adds Bare where no plant may stand. */
		static constexpr int Bare = 32;
		int Kind(int I, int J) const
		{
			const int Value = Kinds[Index(I, J)];
			return Value == Hole ? static_cast<int>(Hole) : Value % Bare;
		}

		int KindAt(double X, double Y) const
		{
			return Kind(static_cast<int>(std::floor(X / Cell)), static_cast<int>(std::floor(Y / Cell)));
		}

		bool IsBare(double X, double Y) const
		{
			return Kinds[Index(static_cast<int>(std::floor(X / Cell)), static_cast<int>(std::floor(Y / Cell)))] >= Bare;
		}

		/** The height of the finest triangles, so things placed with it stand exactly on the ground. */
		double HeightAt(double X, double Y) const
		{
			const double U = X / Cell;
			const double V = Y / Cell;
			const int I = static_cast<int>(std::floor(U));
			const int J = static_cast<int>(std::floor(V));
			const double A = U - I;
			const double B = V - J;
			const double H00 = Point(I, J);
			const double H11 = Point(I + 1, J + 1);
			return A > B
				? H00 + (Point(I + 1, J) - H00) * A + (H11 - Point(I + 1, J)) * B
				: H00 + (Point(I, J + 1) - H00) * B + (H11 - Point(I, J + 1)) * A;
		}

		/** How deep the water is over the ground. Zero or less on dry land. */
		double DepthAt(double X, double Y) const
		{
			double Level = 0.0;
			const int I = static_cast<int>(std::lround(X / Cell));
			const int J = static_cast<int>(std::lround(Y / Cell));
			return WaterPoint(I, J, Level) ? Level - HeightAt(X, Y) : 0.0;
		}
	};

	/** A square of ground, always 64 by 64 squares. Each level is twice as wide and half as fine as the one before. */
	struct FPatch
	{
		static constexpr int Quads = 64;
		static constexpr int TopLevel = 5;

		int Level = 0;
		int X = 0;
		int Y = 0;

		int Step() const { return 1 << Level; }
		double Size(const FGround& Ground) const { return Quads * Step() * Ground.Cell; }
		bool operator==(const FPatch& B) const { return Level == B.Level && X == B.X && Y == B.Y; }

		bool Overlaps(const FPatch& B) const
		{
			const FPatch& Small = Level <= B.Level ? *this : B;
			const FPatch& Big = Level <= B.Level ? B : *this;
			const int Up = Big.Level - Small.Level;
			return (Small.X >> Up) == Big.X && (Small.Y >> Up) == Big.Y;
		}
	};

	/** From a place to the nearest point of a patch, seen from above. */
	inline double PatchDistance(const FGround& Ground, const FPatch& Patch, const FVec& From)
	{
		const double Size = Patch.Size(Ground);
		const double X = std::max({Patch.X * Size - From.X, From.X - (Patch.X + 1) * Size, 0.0});
		const double Y = std::max({Patch.Y * Size - From.Y, From.Y - (Patch.Y + 1) * Size, 0.0});
		return std::sqrt(X * X + Y * Y);
	}

	/** Covers the whole map once, with fine patches near the viewers and wide ones far away. */
	inline void SelectPatches(const FGround& Ground, const std::vector<FVec>& Viewers, std::vector<FPatch>& Out)
	{
		struct FLocal
		{
			static void Visit(const FGround& Ground, const std::vector<FVec>& Viewers, const FPatch& Patch, std::vector<FPatch>& Out)
			{
				const int Span = FPatch::Quads * Patch.Step();
				if (Patch.X * Span >= Ground.Width - 1 || Patch.Y * Span >= Ground.Height - 1)
				{
					return;
				}
				bool bSplit = false;
				for (const FVec& Viewer : Viewers)
				{
					bSplit |= PatchDistance(Ground, Patch, Viewer) < Patch.Size(Ground) * 0.9;
				}
				if (Patch.Level == 0 || !bSplit)
				{
					Out.push_back(Patch);
					return;
				}
				for (int I = 0; I < 4; ++I)
				{
					Visit(Ground, Viewers, {Patch.Level - 1, Patch.X * 2 + I % 2, Patch.Y * 2 + I / 2}, Out);
				}
			}
		};
		const int Span = FPatch::Quads << FPatch::TopLevel;
		for (int Y = 0; Y * Span < Ground.Height - 1; ++Y)
		{
			for (int X = 0; X * Span < Ground.Width - 1; ++X)
			{
				FLocal::Visit(Ground, Viewers, {FPatch::TopLevel, X, Y}, Out);
			}
		}
	}

	/** The ground and water of one patch, one surface for each kind. Points are measured from the patch's own corner. */
	inline std::vector<FSurface> BuildPatch(const FGround& Ground, const FPatch& Patch)
	{
		constexpr int N = FPatch::Quads;
		const int Step = Patch.Step();
		const int I0 = Patch.X * N * Step;
		const int J0 = Patch.Y * N * Step;
		const double Quad = Step * Ground.Cell;

		std::vector<FSurface> Out;
		std::vector<std::vector<int>> Slots;    // for each surface, which of its points a grid point became
		auto Find = [&Out, &Slots](int Kind) -> int
		{
			for (int S = 0; S < static_cast<int>(Out.size()); ++S)
			{
				if (Out[S].Kind == Kind)
				{
					return S;
				}
			}
			Out.emplace_back();
			Out.back().Kind = Kind;
			// The ring outside the grid is the skirt.
			Slots.emplace_back((N + 3) * (N + 3), -1);
			return static_cast<int>(Out.size()) - 1;
		};

		// A grid point from -1 to N + 1. The outermost ring hangs down from the edge and hides the gap to a coarser neighbour.
		auto Place = [&](int S, int I, int J, bool bWater, double Level) -> int
		{
			int& Slot = Slots[S][(J + 1) * (N + 3) + I + 1];
			if (Slot >= 0)
			{
				return Slot;
			}
			const int GridI = std::clamp(I, 0, N);
			const int GridJ = std::clamp(J, 0, N);
			const int GI = std::min(I0 + GridI * Step, Ground.Width - 1);
			const int GJ = std::min(J0 + GridJ * Step, Ground.Height - 1);
			FVec Point{(GI - I0) * Ground.Cell, (GJ - J0) * Ground.Cell, 0.0};
			FVec Normal{0.0, 0.0, 1.0};
			if (bWater)
			{
				double Own = 0.0;
				Point.Z = Ground.WaterPoint(GI, GJ, Own) ? Own : Level;
			}
			else
			{
				Point.Z = Ground.Point(GI, GJ) - (I != GridI || J != GridJ ? Quad * 1.5 : 0.0);
				Normal = Unit({Ground.Point(GI - Step, GJ) - Ground.Point(GI + Step, GJ),
					Ground.Point(GI, GJ - Step) - Ground.Point(GI, GJ + Step), 2.0 * Quad});
			}
			Slot = static_cast<int>(Out[S].Points.size());
			Out[S].Points.push_back(Point);
			Out[S].Normals.push_back(Normal);
			return Slot;
		};

		for (int J = -1; J <= N; ++J)
		{
			for (int I = -1; I <= N; ++I)
			{
				const bool bSkirt = I < 0 || J < 0 || I == N || J == N;
				if (bSkirt && (I < 0 || I == N) && (J < 0 || J == N))
				{
					continue;
				}
				const int GI = I0 + std::clamp(I, 0, N - 1) * Step;
				const int GJ = J0 + std::clamp(J, 0, N - 1) * Step;
				if (GI >= Ground.Width - 1 || GJ >= Ground.Height - 1)
				{
					continue;
				}

				int Kind = Ground.Kind(GI + Step / 2, GJ + Step / 2);
				if (Kind >= Water)
				{
					Kind = Step > 1 ? static_cast<int>(Verge) : static_cast<int>(Hole);
				}
				// Where the ground slopes across, the same diagonal as in HeightAt.
				if (Kind != Hole)
				{
					const int S = Find(Kind);
					const int A = Place(S, I, J, false, 0.0);
					const int B = Place(S, I + 1, J, false, 0.0);
					const int C = Place(S, I + 1, J + 1, false, 0.0);
					const int D = Place(S, I, J + 1, false, 0.0);
					for (const int Corner : {A, C, B, A, D, C})
					{
						Out[S].Corners.push_back(Corner);
					}
				}

				if (!bSkirt)
				{
					bool bWet = false;
					bool bAny = false;
					double Highest = -1e9;
					for (int Corner = 0; Corner < 4; ++Corner)
					{
						const int CI = std::min(GI + Corner % 2 * Step, Ground.Width - 1);
						const int CJ = std::min(GJ + Corner / 2 * Step, Ground.Height - 1);
						double Level = 0.0;
						if (Ground.WaterPoint(CI, CJ, Level))
						{
							bAny = true;
							Highest = std::max(Highest, Level);
							bWet |= Level > Ground.Point(CI, CJ);
						}
					}
					if (bWet && bAny)
					{
						const int S = Find(Water);
						const int A = Place(S, I, J, true, Highest);
						const int B = Place(S, I + 1, J, true, Highest);
						const int C = Place(S, I + 1, J + 1, true, Highest);
						const int D = Place(S, I, J + 1, true, Highest);
						for (const int Corner : {A, C, B, A, D, C})
						{
							Out[S].Corners.push_back(Corner);
						}
					}
				}
			}
		}
		return Out;
	}

	// ---------------------------------------------------------------- roads

	enum class ESpan : unsigned char { Bridge, Tunnel };

	struct FSpan
	{
		ESpan Type = ESpan::Bridge;
		int From = 0;       // first and last road point
		int To = 0;
	};

	struct FRoad
	{
		double Width = 10.0;
		std::vector<FVec> Points;
		std::vector<FSpan> Spans;
	};

	/** The road from one of its points to another, with its line, and the bridges and tunnel on the way. */
	inline std::vector<FSurface> BuildRoad(const FGround& Ground, const FRoad& Road, int From, int To, const FVec& Corner)
	{
		FSurface Top, Line, Stone;
		Top.Kind = Tar;
		Line.Kind = Paint;
		Stone.Kind = Concrete;
		const int Last = static_cast<int>(Road.Points.size()) - 1;
		const double Half = Road.Width / 2.0;

		auto Side = [&Road, Last](int I)
		{
			FVec Way = Road.Points[std::min(I + 1, Last)] - Road.Points[std::max(I - 1, 0)];
			Way.Z = 0.0;
			Way = Unit(Way);
			return FVec{-Way.Y, Way.X, 0.0};
		};
		// Across is to the right of the road, High is up from its surface.
		auto At = [&](int I, double Across, double High)
		{
			return Road.Points[I] + Side(I) * Across + FVec{0.0, 0.0, High} - Corner;
		};
		// A beam along the road between two points.
		auto Beam = [&At, &Side](FSurface& Into, int I, double Left, double Right, double Low, double High, bool bEnds)
		{
			const FVec Up{0.0, 0.0, 1.0};
			const FVec A0 = At(I, Left, Low), B0 = At(I, Right, Low), C0 = At(I, Right, High), D0 = At(I, Left, High);
			const FVec A1 = At(I + 1, Left, Low), B1 = At(I + 1, Right, Low), C1 = At(I + 1, Right, High), D1 = At(I + 1, Left, High);
			Into.AddFace(D0, C0, C1, D1, Up);
			Into.AddFace(A0, B0, B1, A1, Up * -1.0);
			Into.AddFace(B0, C0, C1, B1, Side(I));
			Into.AddFace(A0, D0, D1, A1, Side(I) * -1.0);
			if (bEnds)
			{
				Into.AddFace(A0, B0, C0, D0, A0 - A1);
				Into.AddFace(A1, B1, C1, D1, A1 - A0);
			}
		};

		for (int I = From; I < To; ++I)
		{
			const FSpan* Span = nullptr;
			for (const FSpan& Each : Road.Spans)
			{
				if (I >= Each.From && I < Each.To)
				{
					Span = &Each;
				}
			}
			const bool bBridge = Span && Span->Type == ESpan::Bridge;
			const bool bTunnel = Span && Span->Type == ESpan::Tunnel;

			// Thick enough that no gap shows between the road and the ground beside it.
			Beam(Top, I, -Half, Half, bBridge ? -0.3 : -0.6, 0.0, false);
			if (Road.Width >= 7.0 && I % 3 != 2)
			{
				Line.AddFace(At(I, -0.08, 0.012), At(I, 0.08, 0.012), At(I + 1, 0.08, 0.012), At(I + 1, -0.08, 0.012), {0.0, 0.0, 1.0});
			}

			if (bBridge)
			{
				Beam(Stone, I, -Half - 0.4, Half + 0.4, -1.1, -0.3, false);
				for (const double Edge : {-Half - 0.4, Half + 0.1})
				{
					Beam(Stone, I, Edge, Edge + 0.3, -0.3, 0.25, false);
					Beam(Stone, I, Edge + 0.08, Edge + 0.22, 0.85, 1.0, false);
					// A post at every point holds the rail.
					const FVec Foot = At(I, Edge + 0.15, 0.25);
					const FVec Head = At(I, Edge + 0.15, 0.85);
					for (const FVec& Out : {FVec{1, 0, 0}, FVec{-1, 0, 0}, FVec{0, 1, 0}, FVec{0, -1, 0}})
					{
						const FVec Over = FVec{-Out.Y, Out.X, 0.0} * 0.08;
						const FVec Push = Out * 0.08;
						Stone.AddFace(Foot + Push - Over, Foot + Push + Over, Head + Push + Over, Head + Push - Over, Out);
					}
				}
				// A pier every 30 m, down to the river bed.
				if ((I - Span->From) % 6 == 3)
				{
					const FVec& Middle = Road.Points[I];
					const double Bed = Ground.HeightAt(Middle.X, Middle.Y) - 1.0 - Middle.Z;
					const FVec Along = Unit(Road.Points[I + 1] - Middle) * 0.6;
					const FVec Wide = Side(I) * (Half * 0.7);
					const FVec Foot = At(I, 0.0, Bed);
					const FVec Head = At(I, 0.0, -1.1);
					if (Bed < -1.5)
					{
						Stone.AddFace(Foot + Along - Wide, Foot + Along + Wide, Head + Along + Wide, Head + Along - Wide, Along);
						Stone.AddFace(Foot - Along - Wide, Foot - Along + Wide, Head - Along + Wide, Head - Along - Wide, Along * -1.0);
						Stone.AddFace(Foot + Wide - Along, Foot + Wide + Along, Head + Wide + Along, Head + Wide - Along, Wide);
						Stone.AddFace(Foot - Wide - Along, Foot - Wide + Along, Head - Wide + Along, Head - Wide - Along, Wide * -1.0);
					}
				}
			}
			if (bTunnel)
			{
				const double Wall = Half + 0.6;
				const bool bMouth = I == Span->From || I == Span->To - 1;
				Beam(Stone, I, -Wall, -Half, -0.6, 0.2, false);
				Beam(Stone, I, Half, Wall, -0.6, 0.2, false);
				Beam(Stone, I, -Wall - 0.6, -Wall, -0.6, 6.0, bMouth);
				Beam(Stone, I, Wall, Wall + 0.6, -0.6, 6.0, bMouth);
				Beam(Stone, I, -Wall - 0.6, Wall + 0.6, 6.0, 6.8, bMouth);
				// A stone front at each end covers the edge of the opening in the hill.
				if (bMouth)
				{
					Beam(Stone, I, -Wall - 9.0, -Wall - 0.6, -3.0, 9.0, true);
					Beam(Stone, I, Wall + 0.6, Wall + 9.0, -3.0, 9.0, true);
					Beam(Stone, I, -Wall - 9.0, Wall + 9.0, 6.8, 11.0, true);
				}
			}
		}

		std::vector<FSurface> Out;
		for (FSurface* Surface : {&Top, &Line, &Stone})
		{
			if (!Surface->Corners.empty())
			{
				Out.push_back(std::move(*Surface));
			}
		}
		return Out;
	}

	// ---------------------------------------------------------------- trees

	struct FGrowth
	{
		int Ground = 0;             // the kind it grows on
		int Tree = 0;
		double PerHectare = 0.0;
		double From = 1.0;          // size, 1 is as modelled
		double To = 1.0;
		double Rows = 0.0;          // metres between rows, or 0 for no order
		double InRow = 0.0;         // metres between two in a row. 0 with Rows set means the rows follow the hill.
		double Within = 0.0;        // only drawn this near, in metres. 0 means as far as trees are drawn.
	};

	struct FTree
	{
		int Tree = 0;
		FVec Place;
		double Scale = 1.0;
		double Turn = 0.0;          // radians
		double Rank = 0.0;          // 0 to 1. Far away only the trees with a low rank are drawn.
	};

	constexpr double TreeCell = 64.0;

	/**
	 * The plants of one square of the map. The same ones come out on every machine, because nothing but the map
	 * and the square's own number goes in. Near says whether to make the ones that are only drawn close by, or all the others.
	 */
	inline void ScatterTrees(const FGround& Ground, const std::vector<FGrowth>& Rules, int CellX, int CellY, bool bNear, std::vector<FTree>& Out)
	{
		std::uint64_t State = (static_cast<std::uint64_t>(static_cast<std::uint32_t>(CellX)) << 32 | static_cast<std::uint32_t>(CellY)) ^ 0x4b65'7261'6c61ull;
		auto Next = [&State]() -> double
		{
			State += 0x9e3779b97f4a7c15ull;
			std::uint64_t Z = State;
			Z = (Z ^ (Z >> 30)) * 0xbf58476d1ce4e5b9ull;
			Z = (Z ^ (Z >> 27)) * 0x94d049bb133111ebull;
			return static_cast<double>((Z ^ (Z >> 31)) >> 11) * (1.0 / 9007199254740992.0);
		};

		const double WorldX = (Ground.Width - 1) * Ground.Cell;
		const double WorldY = (Ground.Height - 1) * Ground.Cell;
		for (const FGrowth& Rule : Rules)
		{
			if ((Rule.Within > 0.0) != bNear)
			{
				continue;
			}
			const bool bGrid = Rule.Rows > 0.0 && Rule.InRow > 0.0;
			const bool bAlongHill = Rule.Rows > 0.0 && Rule.InRow <= 0.0;
			const int Across = bGrid ? std::max(1, static_cast<int>(std::lround(TreeCell / Rule.Rows))) : 0;
			const int Down = bGrid ? std::max(1, static_cast<int>(std::lround(TreeCell / Rule.InRow))) : 0;
			const int Count = bGrid ? Across * Down : static_cast<int>(Rule.PerHectare * TreeCell * TreeCell / 10000.0 + Next());
			for (int I = 0; I < Count; ++I)
			{
				FTree Tree;
				Tree.Tree = Rule.Tree;
				const double A = Next();
				const double B = Next();
				// A planted tree is up to half a metre off its row.
				double X = (CellX + (bGrid ? (I % Across + 0.5) / Across : A)) * TreeCell + (bGrid ? A - 0.5 : 0.0);
				double Y = (CellY + (bGrid ? (I / Across + 0.5) / Down : B)) * TreeCell + (bGrid ? B - 0.5 : 0.0);
				Tree.Scale = Rule.From + (Rule.To - Rule.From) * Next();
				Tree.Turn = 6.283185307179586 * Next();
				Tree.Rank = Next();
				if (X < 0.0 || Y < 0.0 || X >= WorldX || Y >= WorldY || Ground.KindAt(X, Y) != Rule.Ground)
				{
					continue;
				}
				const double SlopeX = (Ground.HeightAt(X + 2.0, Y) - Ground.HeightAt(X - 2.0, Y)) / 4.0;
				const double SlopeY = (Ground.HeightAt(X, Y + 2.0) - Ground.HeightAt(X, Y - 2.0)) / 4.0;
				const double Slope = std::sqrt(SlopeX * SlopeX + SlopeY * SlopeY);
				if (Slope > 0.78)
				{
					continue;   // steeper than 38 degrees
				}
				if (bAlongHill && Slope > 0.08)
				{
					// Move up or down to the nearest of the heights where a row runs, and lie along it.
					const double Rise = std::max(0.25, std::round(Slope * Rule.Rows * 4.0) / 4.0);
					const double H = Ground.HeightAt(X, Y);
					const double Move = (std::round(H / Rise) * Rise - H) / (Slope * Slope);
					X += SlopeX * Move;
					Y += SlopeY * Move;
					Tree.Turn = std::atan2(SlopeX, -SlopeY);
				}
				else if (bAlongHill)
				{
					X = std::round(X / Rule.Rows) * Rule.Rows;
					Tree.Turn = 1.5707963267948966;
				}
				Tree.Place = {X, Y, Ground.HeightAt(X, Y)};

				// Not on or beside a road, near a building or in water.
				const double Depth = Ground.DepthAt(X, Y);
				bool bClear = (Depth < -0.2 || Depth == 0.0) && !Ground.IsBare(X, Y);
				for (const FVec& Off : {FVec{2.5, 0, 0}, FVec{-2.5, 0, 0}, FVec{0, 2.5, 0}, FVec{0, -2.5, 0}})
				{
					const int Kind = Ground.KindAt(X + Off.X, Y + Off.Y);
					bClear &= Kind != Verge && Kind != Hole;
				}
				if (bClear)
				{
					Out.push_back(Tree);
				}
			}
		}
	}
}
