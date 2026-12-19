using System;
using NachosRumble.Core;

namespace NachosRumble.Simulation
{
    [Serializable]
    public sealed class MovementProfile
    {
        public float Walk = 6.2f;
        public float Sprint = 9f;
        public float Crouch = 3.4f;
        public float Acceleration = 46f;
        public float Braking = 55f;
        public float AirControl = 12f;
        public float JumpSpeed = 8.2f;
        public float Gravity = 24f;
        public float GroundSnap = 2f;
        public int GraceTicks = 5;
        public int BufferTicks = 6;
        public float Height = 1.85f;
        public float LowHeight = 1.15f;
        public float Radius = 0.35f;
        public float StepHeight = 0.3f;
        public float SlopeLimit = 48f;
    }

    public struct MoveInput
    {
        public float X;
        public float Z;
        public bool Sprint;
        public bool Crouch;
        public bool JumpPressed;
    }

    [Flags]
    public enum Contact
    {
        None = 0,
        Ground = 1,
        Ceiling = 2,
    }

    public interface IPlayerBody
    {
        bool CanStand { get; }
        Contact Sweep(float x, float y, float z, bool crouched);
    }

    public sealed class PlayerMovement : ISimulationStep
    {
        private const float Step = 1f / BootstrapMetadata.SimulationTickRateHz;
        private readonly MovementProfile tuning;
        private readonly IPlayerBody body;
        private long jumpThrough;
        private long groundThrough;

        public MoveInput Input;
        public bool Grounded { get; private set; }
        public bool Crouched { get; private set; }
        public float VelocityX { get; private set; }
        public float VelocityZ { get; private set; }
        public float VelocityY { get; private set; }

        public PlayerMovement(MovementProfile tuning, IPlayerBody body)
        {
            this.tuning = tuning ?? throw new ArgumentNullException(nameof(tuning));
            this.body = body ?? throw new ArgumentNullException(nameof(body));
            Reset();
        }

        public void Reset()
        {
            Input = default;
            VelocityX = VelocityY = VelocityZ = 0;
            Grounded = Crouched = false;
            jumpThrough = groundThrough = -1;
        }

        public void Simulate(long tick)
        {
            Crouched = Input.Crouch || (Crouched && !body.CanStand);
            float speed =
                Crouched ? tuning.Crouch
                : Input.Sprint ? tuning.Sprint
                : tuning.Walk;
            float length = MathF.Sqrt(Input.X * Input.X + Input.Z * Input.Z);
            float scale = speed / MathF.Max(1f, length);
            float dx = Input.X * scale - VelocityX;
            float dz = Input.Z * scale - VelocityZ;
            float change = MathF.Sqrt(dx * dx + dz * dz);
            float rate =
                !Grounded ? tuning.AirControl
                : length > 0 ? tuning.Acceleration
                : tuning.Braking;
            if (Grounded || length > 0)
            {
                float fraction = change > 0 ? MathF.Min(1f, rate * Step / change) : 0;
                VelocityX += dx * fraction;
                VelocityZ += dz * fraction;
            }

            if (Input.JumpPressed)
            {
                jumpThrough = tick + tuning.BufferTicks - 1;
                Input.JumpPressed = false;
            }
            if (Grounded)
            {
                groundThrough = tick + tuning.GraceTicks;
            }
            if (!Crouched && tick <= jumpThrough && tick <= groundThrough)
            {
                VelocityY = tuning.JumpSpeed;
                jumpThrough = groundThrough = -1;
            }
            else
            {
                VelocityY = Grounded ? -tuning.GroundSnap : VelocityY - tuning.Gravity * Step;
            }

            Contact contact = body.Sweep(
                VelocityX * Step,
                VelocityY * Step,
                VelocityZ * Step,
                Crouched
            );
            Grounded = (contact & Contact.Ground) != 0 && VelocityY <= 0;
            if (Grounded || ((contact & Contact.Ceiling) != 0 && VelocityY > 0))
            {
                VelocityY = 0;
            }
        }
    }
}
