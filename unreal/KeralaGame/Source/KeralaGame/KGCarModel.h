// How the car behaves on the road, with no Unreal code in it, so Tools/tests/car_test.cpp can
// drive the same formulas without Unreal. Units: metres, kilograms, seconds, newtons, radians.
#pragma once

#include <algorithm>
#include <cmath>

namespace KGCarModel
{
	struct FSpec
	{
		double Mass = 1180.0;
		double TopSpeed = 32.0;         // m/s, about 115 km/h
		double ReverseTopSpeed = 8.0;
		double DriveForce = 4800.0;     // all driven wheels together
		double BrakeForce = 10500.0;    // all wheels together
		double MaxSteer = 0.58;         // at walking pace
		double Grip = 1.05;             // tyre force as a share of the load on the wheel
		double TravelUp = 0.15;         // how far a wheel can rise from its resting place
		double TravelDown = 0.12;       // how far it can drop
		int WheelCount = 4;
		int DrivenCount = 2;
	};

	struct FInput
	{
		double Throttle = 0.0;          // 1 forward, -1 brake and then reverse
		double Steer = 0.0;             // 1 right, -1 left
		bool bHandbrake = false;
	};

	struct FWheel
	{
		double Compression = 0.0;       // metres pushed up from fully dropped, 0 when off the ground
		double CompressionSpeed = 0.0;
		double ForwardSpeed = 0.0;      // of the tyre over the road, along the wheel
		double SideSpeed = 0.0;         // and across it, positive to the right
		bool bDriven = false;
		bool bRear = false;
	};

	struct FForce
	{
		double Up = 0.0;
		double Forward = 0.0;
		double Side = 0.0;
	};

	inline double Clamp(double Value, double Low, double High)
	{
		return std::max(Low, std::min(High, Value));
	}

	/** Less steering at speed, so the car does not spin at 80 km/h. */
	inline double SteerAngle(const FSpec& Spec, double Steer, double Speed)
	{
		return Spec.MaxSteer * Clamp(Steer, -1.0, 1.0) / (1.0 + std::pow(std::abs(Speed) / 11.0, 1.6));
	}

	/** CarSpeed is the forward speed of the whole car. */
	inline FForce WheelForce(const FSpec& Spec, const FInput& Input, const FWheel& Wheel, double CarSpeed, double DeltaTime)
	{
		FForce Out;
		if (Wheel.Compression <= 0.0)
		{
			return Out;
		}

		// The spring holds one wheel's share of the car exactly at the resting height.
		const double Share = Spec.Mass / Spec.WheelCount;
		const double Spring = Share * 9.81 / Spec.TravelDown;
		const double Damper = std::sqrt(Spring * Share);
		Out.Up = Clamp(Spring * Wheel.Compression + Damper * Wheel.CompressionSpeed, 0.0, Share * 9.81 * 4.0);

		// The most force that slows a wheel without pushing it back the other way.
		const double Step = std::max(DeltaTime, 1.0 / 120.0);
		const double StopForward = std::abs(Wheel.ForwardSpeed) * Share / Step * 0.4;
		const double Against = Wheel.ForwardSpeed > 0.0 ? -1.0 : 1.0;
		const double Throttle = Clamp(Input.Throttle, -1.0, 1.0);

		const bool bBraking = (Throttle < 0.0 && CarSpeed > 0.8) || (Throttle > 0.0 && CarSpeed < -0.8);
		if (Input.bHandbrake && Wheel.bRear)
		{
			Out.Forward = Against * std::min(StopForward, Spec.Grip * Out.Up);
		}
		else if (bBraking)
		{
			Out.Forward = Against * std::min(StopForward, Spec.BrakeForce / Spec.WheelCount * std::abs(Throttle));
		}
		else if (Throttle != 0.0)
		{
			if (Wheel.bDriven)
			{
				const double Top = Throttle > 0.0 ? Spec.TopSpeed : Spec.ReverseTopSpeed;
				const double Used = Clamp(std::abs(CarSpeed) / Top, 0.0, 1.0);
				Out.Forward = Spec.DriveForce / Spec.DrivenCount * Throttle * (1.0 - Used * Used);
			}
		}
		else
		{
			// Rolling to a stop when no key is held.
			Out.Forward = Against * std::min(StopForward, Share * 0.9);
		}

		Out.Side = -Wheel.SideSpeed * Share / Step * 0.4;

		// A tyre has only so much grip to share between turning and driving.
		double Grip = Spec.Grip * Out.Up;
		if (Input.bHandbrake && Wheel.bRear)
		{
			Grip *= 0.7;
		}
		const double Total = std::sqrt(Out.Forward * Out.Forward + Out.Side * Out.Side);
		if (Total > Grip)
		{
			Out.Forward *= Grip / Total;
			Out.Side *= Grip / Total;
		}
		return Out;
	}

	/** Turning forces act this far up from the road towards the centre of mass, so the car leans but does not roll over. */
	constexpr double SideForceLift = 0.7;
}
