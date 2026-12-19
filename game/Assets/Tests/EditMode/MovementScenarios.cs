using System;
using NachosRumble.Simulation;

namespace NachosRumble.Tests.EditMode
{
    public static class MovementScenarios
    {
        private sealed class Terrain : IPlayerBody
        {
            public float X,
                Y,
                Z;
            public float Floor;
            public bool CanStand { get; set; } = true;
            public bool Course;

            public Contact Sweep(float x, float y, float z, bool crouched)
            {
                X += x;
                Z += z;
                if (Course)
                {
                    // One metre ramp, four 20 cm steps and a drop to ground.
                    Floor =
                        Z < 4 ? Z * 0.25f
                        : Z < 9 ? 1 + 0.2f * MathF.Min(4, MathF.Floor(Z - 4))
                        : 0;
                    CanStand = Z < 12 || Z >= 15;
                    if (!CanStand && !crouched)
                    {
                        throw new InvalidOperationException("Entered low tunnel while standing.");
                    }
                }
                Y += y;
                if (Y > Floor)
                {
                    return Contact.None;
                }
                Y = Floor;
                return Contact.Ground;
            }
        }

        private static void Check(bool ok, string reason)
        {
            if (!ok)
            {
                throw new InvalidOperationException(reason);
            }
        }

        private sealed class Replay : ISimulationStep
        {
            public readonly Terrain Body = new Terrain { Course = true };
            private readonly PlayerMovement motor;

            public Replay() => motor = new PlayerMovement(new MovementProfile(), Body);

            public void Simulate(long tick)
            {
                motor.Input = new MoveInput
                {
                    Z = 1,
                    Sprint = tick < 70,
                    Crouch = Body.Z > 11 && Body.Z < 13,
                    JumpPressed = tick == 225,
                };
                motor.Simulate(tick);
                if (tick == 235)
                    Check(Body.Y > 0.5f, "No jump.");
            }
        }

        public static void Run()
        {
            float reference = 0;
            foreach (int fps in new[] { 60, 120, 144, 240 })
            {
                var replay = new Replay();
                var clock = new SimulationClock(replay, fps, 0);
                for (int frame = 1; frame <= fps * 6; frame++)
                {
                    clock.AdvanceTo(frame);
                }
                var body = replay.Body;
                Check(body.Z > 30 && body.Y == 0, "Did not complete the terrain fixture.");
                if (fps == 60)
                    reference = body.Z;
                Check(MathF.Abs(body.Z - reference) < 0.01f, "Frame-dependent travel.");
            }

            var tuning = new MovementProfile();
            foreach (int offset in new[] { 0, 1 })
            {
                var body = new Terrain();
                var motor = new PlayerMovement(tuning, body);
                motor.Simulate(1);
                body.Floor = -100;
                motor.Simulate(2);
                long press = 2 + tuning.GraceTicks + offset;
                for (int tick = 3; tick <= press; tick++)
                {
                    motor.Input.JumpPressed = tick == press;
                    motor.Simulate(tick);
                }
                Check((motor.VelocityY > 0) == (offset == 0), "Ledge grace boundary.");
                motor.Reset();
                body.Floor = -100;
                body.Y = 0;
                motor.Input.JumpPressed = true;
                long landing = tuning.BufferTicks - 1 + offset;
                for (int tick = 1; tick <= landing + 1; tick++)
                {
                    if (tick == landing)
                        body.Floor = body.Y;
                    motor.Simulate(tick);
                }
                Check((motor.VelocityY > 0) == (offset == 0), "Jump buffer boundary.");
            }

            var runner = new PlayerMovement(tuning, new Terrain());
            runner.Input = new MoveInput
            {
                X = 1,
                Z = 1,
                Sprint = true,
            };
            for (int tick = 1; tick <= 60; tick++)
                runner.Simulate(tick);
            float speed = MathF.Sqrt(
                runner.VelocityX * runner.VelocityX + runner.VelocityZ * runner.VelocityZ
            );
            Check(MathF.Abs(speed - tuning.Sprint) < 0.001f, "Diagonal speed boost.");
            runner.Input = default;
            for (int tick = 61; tick <= 75; tick++)
                runner.Simulate(tick);
            Check(runner.VelocityX == 0 && runner.VelocityZ == 0, "Brake did not stop.");
        }
    }
}
