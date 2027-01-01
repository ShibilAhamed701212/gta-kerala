// Drives the car's own formulas on a flat road, without Unreal, to see that it stands still, speeds up,
// stops, turns and stays on its wheels. Unreal's physics will differ in detail.
//
//     g++ -std=c++17 -O2 -Wall -Wextra -o /tmp/car_test car_test.cpp && /tmp/car_test

#include "../../Source/KeralaGame/KGCarModel.h"

#include <cstdio>
#include <vector>

using namespace KGCarModel;

struct Vec
{
	double X = 0, Y = 0, Z = 0;
	Vec operator+(Vec B) const { return {X + B.X, Y + B.Y, Z + B.Z}; }
	Vec operator-(Vec B) const { return {X - B.X, Y - B.Y, Z - B.Z}; }
	Vec operator*(double S) const { return {X * S, Y * S, Z * S}; }
};
static double Dot(Vec A, Vec B) { return A.X * B.X + A.Y * B.Y + A.Z * B.Z; }
static Vec Cross(Vec A, Vec B) { return {A.Y * B.Z - A.Z * B.Y, A.Z * B.X - A.X * B.Z, A.X * B.Y - A.Y * B.X}; }
static Vec Unit(Vec A) { return A * (1.0 / std::sqrt(Dot(A, A))); }
static Vec Turn(Vec A, Vec Axis, double Angle)
{
	return A * std::cos(Angle) + Cross(Axis, A) * std::sin(Angle) + Axis * (Dot(Axis, A) * (1 - std::cos(Angle)));
}

constexpr double CentreHeight = 0.55;

/** The same vehicles as in test-street.json and kerala.json in Content/KeralaData. */
struct Vehicle
{
	const char* Name;
	double Mass, TopSpeedKmh, Radius, Track, Front, Back;
	bool bThreeWheels;
	Vec Box;
};
static const Vehicle Vehicles[] = {
	{"car", 1150, 115, 0.32, 0.68, 1.3, -1.25, false, {4.3, 1.7, 1.28}},
	{"auto", 400, 60, 0.22, 0.55, 1.0, -0.85, true, {2.6, 1.3, 1.43}},
	{"ambassador_mk4", 1180, 115, 0.32, 0.68, 1.42, -1.15, false, {4.4, 1.7, 1.30}},
	{"bajaj_re", 380, 58, 0.22, 0.59, 1.01, -0.82, true, {2.7, 1.4, 1.46}},
	{"maruti_800", 650, 115, 0.27, 0.57, 0.99, -1.03, false, {3.4, 1.4, 0.95}},
	{"maruti_omni", 785, 115, 0.24, 0.55, 1.09, -1.17, false, {3.4, 1.5, 1.36}},
	{"hyundai_santro", 860, 148, 0.30, 0.60, 1.10, -1.27, false, {3.6, 1.6, 1.32}},
	{"mahindra_scorpio", 1820, 145, 0.43, 0.71, 1.39, -1.25, false, {4.5, 1.8, 1.65}},
	{"tata_indica", 990, 148, 0.30, 0.60, 1.10, -1.24, false, {3.7, 1.7, 1.20}},
	{"tata_nexon", 1240, 145, 0.36, 0.69, 1.18, -1.25, false, {4.0, 1.8, 1.27}},
	{"fiat_1100", 920, 115, 0.33, 0.65, 1.33, -1.02, false, {4.0, 1.6, 1.20}},
	{"kerala_police_suv", 1850, 155, 0.37, 0.70, 1.27, -1.39, false, {4.6, 1.9, 1.63}},
};

struct Car
{
	FSpec Spec;
	double Radius;
	Vec Box;
	std::vector<Vec> Hubs;   // from the centre of mass: X forward, Y right, Z up
	Vec At{0, 0, CentreHeight + 0.1}, Velocity, Spin;
	Vec Forward{1, 0, 0}, Right{0, 1, 0}, Up{0, 0, 1};
	double Steer = 0;

	explicit Car(const Vehicle& V) : Radius(V.Radius), Box(V.Box)
	{
		// The same sums as AKGCar::Build.
		Spec.Mass = V.Mass;
		Spec.TopSpeed = V.TopSpeedKmh / 3.6;
		Spec.DriveForce = V.Mass * 4.1;
		Spec.BrakeForce = V.Mass * 8.9;
		Spec.WheelCount = V.bThreeWheels ? 3 : 4;
		const double Balance = (V.bThreeWheels ? V.Front + 2 * V.Back : 2 * V.Front + 2 * V.Back) / Spec.WheelCount;
		const double Z = V.Radius - CentreHeight;
		if (V.bThreeWheels) Hubs = {{V.Front - Balance, 0, Z}};
		else Hubs = {{V.Front - Balance, -V.Track, Z}, {V.Front - Balance, V.Track, Z}};
		Hubs.push_back({V.Back - Balance, -V.Track, Z});
		Hubs.push_back({V.Back - Balance, V.Track, Z});
	}

	double Speed() const { return Dot(Velocity, Forward); }

	void Step(const FInput& Input, double Dt)
	{
		Steer += (SteerAngle(Spec, Input.Steer, Speed()) - Steer) * std::min(1.0, 8 * Dt);
		// Forces are worked out once a frame and physics runs in smaller steps, as in the project's settings.
		Vec Force, Torque;
		for (const Vec& Place : Hubs)
		{
			const bool bFront = Place.X > 0;
			const Vec Hub = Forward * Place.X + Right * Place.Y + Up * Place.Z;
			const Vec Start = At + Hub + Up * Spec.TravelUp;
			const double Length = Spec.TravelUp + Spec.TravelDown + Radius;
			const double Distance = Up.Z > 0.1 ? Start.Z / Up.Z : 1e9;
			if (Distance >= Length || Distance <= 0) continue;
			const Vec Point = Start - Up * Distance;
			const Vec Slide = Velocity + Cross(Spin, Point - At);
			Vec Along = bFront ? Turn(Forward, Up, Steer) : Forward;
			Along = Unit({Along.X, Along.Y, 0});
			const Vec Across = Cross({0, 0, 1}, Along);
			FWheel Wheel;
			Wheel.Compression = Length - Distance;
			Wheel.CompressionSpeed = -Dot(Slide, Up);
			Wheel.ForwardSpeed = Dot(Slide, Along);
			Wheel.SideSpeed = Dot(Slide, Across);
			Wheel.bDriven = Wheel.bRear = !bFront;
			const FForce Out = WheelForce(Spec, Input, Wheel, Speed(), Dt);
			const Vec Push = Up * Out.Up;
			const Vec Tyre = Along * Out.Forward + Across * Out.Side;
			const Vec Raised = Point + Up * (Dot(At - Point, Up) * SideForceLift);
			Force = Force + Push + Tyre;
			Torque = Torque + Cross(Point - At, Push) + Cross(Raised - At, Tyre);
		}
		const int Parts = std::max(1, static_cast<int>(std::ceil(Dt * 60 - 1e-6)));
		const double H = Dt / Parts;
		const Vec Inertia{Spec.Mass / 12 * (Box.Y * Box.Y + Box.Z * Box.Z), Spec.Mass / 12 * (Box.X * Box.X + Box.Z * Box.Z), Spec.Mass / 12 * (Box.X * Box.X + Box.Y * Box.Y)};
		for (int I = 0; I < Parts; ++I)
		{
			Velocity = (Velocity + (Force * (1 / Spec.Mass) + Vec{0, 0, -9.8}) * H) * (1 - 0.02 * H);
			Spin = (Spin + (Forward * (Dot(Torque, Forward) / Inertia.X) + Right * (Dot(Torque, Right) / Inertia.Y) + Up * (Dot(Torque, Up) / Inertia.Z)) * H) * (1 - 0.6 * H);
			At = At + Velocity * H;
			const double Rate = std::sqrt(Dot(Spin, Spin));
			if (Rate > 1e-9)
			{
				Forward = Unit(Turn(Forward, Spin * (1 / Rate), Rate * H));
				Up = Unit(Turn(Up, Spin * (1 / Rate), Rate * H));
				Right = Unit(Cross(Up, Forward));
				Up = Cross(Forward, Right);
			}
		}
	}

	/** The smallest Up.Z seen: 1 is level, 0 is on its side. */
	double Drive(const FInput& Input, double Seconds, double Dt)
	{
		double Lowest = 1;
		for (double T = 0; T < Seconds; T += Dt)
		{
			Step(Input, Dt);
			Lowest = std::min(Lowest, Up.Z);
		}
		return Lowest;
	}
};

static int Failures = 0;
static void Expect(const char* What, double Value, double Low, double High)
{
	const bool bGood = Value >= Low && Value <= High;
	Failures += !bGood;
	std::printf("  %-4s %-44s %8.2f   (%g to %g)\n", bGood ? "ok" : "BAD", What, Value, Low, High);
}

int main()
{
	for (const Vehicle& V : Vehicles)
	for (const double Rate : {120.0, 60.0, 30.0, 20.0})
	{
		std::printf("%s, %g frames a second\n", V.Name, Rate);
		const double Dt = 1 / Rate;
		const FInput Parked{0, 0, true}, Go{1, 0, false}, Brake{-1, 0, false}, Right{1, 1, false}, Slide{0, 1, true}, Roll{0, 0, false};

		Car A(V);
		A.Drive(Parked, 4, Dt);
		Expect("parked: height of centre, m", A.At.Z, CentreHeight - 0.02, CentreHeight + 0.02);
		Expect("parked: creep in 4 s, m", std::hypot(A.At.X, A.At.Y), 0, 0.05);
		Expect("parked: shaking, m/s", std::sqrt(Dot(A.Velocity, A.Velocity)), 0, 0.02);

		double Time = 0;
		while (A.Speed() < 40 / 3.6 && Time < 60) { A.Step(Go, Dt); Time += Dt; }
		Expect("0 to 40 km/h, s", Time, 2, 7);
		A.Drive(Go, 40, Dt);
		Expect("top speed, km/h", A.Speed() * 3.6, V.TopSpeedKmh * 0.88, V.TopSpeedKmh);
		const double From = A.At.X;
		Time = 0;
		while (A.Speed() > 1 && Time < 60) { A.Step(Brake, Dt); Time += Dt; }
		Expect("stopping from top speed, m", A.At.X - From, V.TopSpeedKmh * V.TopSpeedKmh / 300, V.TopSpeedKmh * V.TopSpeedKmh / 140);
		A.Drive(Brake, 6, Dt);
		Expect("reversing, km/h", A.Speed() * 3.6, -30, -10);

		Car B(V);
		B.Drive(Parked, 2, Dt);
		B.Drive(Go, 4, Dt);
		Expect("hard right at speed: most lean, Up.Z", B.Drive(Right, 10, Dt), 0.95, 1);
		Expect("hard right: turns right, Spin.Z", B.Spin.Z, 0.15, 2.5);

		Car C(V);
		C.Drive(Parked, 2, Dt);
		C.Drive(Go, 10, Dt);
		Expect("handbrake turn: most lean, Up.Z", C.Drive(Slide, 6, Dt), 0.93, 1);

		Car D(V);
		D.Drive(Parked, 2, Dt);
		D.Drive(Go, 3, Dt);
		D.Drive(Roll, 30, Dt);
		Expect("rolls to a stop, km/h", std::abs(D.Speed()) * 3.6, 0, 0.5);
	}
	std::printf(Failures ? "%d checks failed\n" : "All checks passed\n", Failures);
	return Failures != 0;
}
