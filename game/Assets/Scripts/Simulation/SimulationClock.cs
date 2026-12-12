using System;
using NachosRumble.Core;

namespace NachosRumble.Simulation
{
    public sealed class SimulationClock
    {
        private const int Rate = BootstrapMetadata.SimulationTickRateHz;
        private readonly ISimulationStep simulation;
        private readonly long frequency;
        private readonly int maxStepsPerFrame;
        private long lastTimestamp;
        private long remainder;

        public SimulationClock(
            ISimulationStep simulation,
            long frequency,
            long startTimestamp,
            int maxStepsPerFrame = 4
        )
        {
            this.simulation = simulation ?? throw new ArgumentNullException(nameof(simulation));
            if (frequency <= 0 || frequency > long.MaxValue / (Rate + 1))
            {
                throw new ArgumentOutOfRangeException(nameof(frequency));
            }
            if (startTimestamp < 0)
            {
                throw new ArgumentOutOfRangeException(nameof(startTimestamp));
            }
            if (maxStepsPerFrame <= 0)
            {
                throw new ArgumentOutOfRangeException(nameof(maxStepsPerFrame));
            }
            this.frequency = frequency;
            this.maxStepsPerFrame = maxStepsPerFrame;
            lastTimestamp = startTimestamp;
        }

        public long CompletedTick { get; private set; }
        public long PendingSteps { get; private set; }
        public int ConsecutiveOverloadFrames { get; private set; }

        // During catch-up show the newest completed state. Never extrapolate past it.
        public float Interpolation =>
            PendingSteps > 0 ? 1f : (float)((double)remainder / frequency);

        // Supply absolute samples from a single monotonic clock, e.g. Stopwatch.GetTimestamp().
        public int AdvanceTo(long timestamp)
        {
            if (timestamp < lastTimestamp)
            {
                throw new ArgumentOutOfRangeException(nameof(timestamp));
            }

            // Split whole seconds before scaling so a long pause cannot overflow the fraction.
            long elapsed = timestamp - lastTimestamp;
            long fraction = elapsed % frequency * Rate + remainder;
            long due = checked(elapsed / frequency * Rate + fraction / frequency);
            PendingSteps = checked(PendingSteps + due);
            remainder = fraction % frequency;
            lastTimestamp = timestamp;

            int count = (int)Math.Min(PendingSteps, maxStepsPerFrame);
            for (int i = 0; i < count; i++)
            {
                long next = checked(CompletedTick + 1);
                simulation.Simulate(next);
                CompletedTick = next;
                PendingSteps--;
            }

            ConsecutiveOverloadFrames = PendingSteps == 0 ? 0 : ConsecutiveOverloadFrames + 1;
            return count;
        }
    }
}
