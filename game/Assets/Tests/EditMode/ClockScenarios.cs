using System;
using NachosRumble.Simulation;

namespace NachosRumble.Tests.EditMode
{
    // Shared by NUnit and the dependency-free command line runner.
    public static class ClockScenarios
    {
        private sealed class Match : ISimulationStep
        {
            private readonly int[] players;
            public readonly int[] Scores = new int[8];
            public readonly int[] Events;
            public int Count { get; private set; }

            public Match(int[] players)
            {
                this.players = players;
                Events = new int[players.Length];
            }

            public void Simulate(long tick)
            {
                Require(tick == Count + 1, "Tick skipped or repeated.");
                int player = players[Count];
                Events[Count++] = player;
                Scores[player]++;
            }
        }

        private static void Require(bool condition, string message)
        {
            if (!condition)
            {
                throw new InvalidOperationException(message);
            }
        }

        public static void Replay(int fps, bool hitch)
        {
            const long frequency = 10000003;
            const long start = 9876543210;
            var inputs = new int[600];
            var expected = new int[8];
            for (int i = 0; i < inputs.Length; i++)
            {
                int slot = (i * 17 + i / 13) % expected.Length;
                inputs[i] = slot;
                expected[slot]++;
            }

            var match = new Match(inputs);
            var clock = new SimulationClock(match, frequency, start);
            bool sawDebt = false;
            for (int frame = 1; frame <= 10 * fps; frame++)
            {
                if (hitch && frame > fps && frame < fps + fps / 2)
                {
                    continue;
                }
                int n = clock.AdvanceTo(start + frame * frequency / fps);
                Require(n >= 0 && n <= 4, "Catch-up cap violated.");
                sawDebt |= clock.PendingSteps > 0;
            }
            Require(sawDebt == hitch, "Unexpected overload state.");
            Require(clock.CompletedTick == 600 && match.Count == 600, "Incorrect tick count.");
            Require(clock.PendingSteps == 0 && clock.Interpolation == 0, "Unpaid clock debt.");
            for (int i = 0; i < expected.Length; i++)
            {
                Require(expected[i] == match.Scores[i], "Score mismatch.");
            }
            for (int i = 0; i < inputs.Length; i++)
            {
                Require(match.Events[i] == inputs[i], "Event order mismatch.");
            }
        }

        public static void Boundaries()
        {
            var match = new Match(new int[60]);
            var clock = new SimulationClock(match, 240, 0);
            Require(clock.AdvanceTo(3) == 0 && clock.Interpolation == 0.75f, "Partial tick.");
            Require(clock.AdvanceTo(4) == 1 && clock.Interpolation == 0f, "Exact boundary.");
            Require(clock.AdvanceTo(4) == 0, "Repeated timestamp.");
            Require(clock.AdvanceTo(240) == 4 && clock.PendingSteps == 55, "Lost debt.");
            Require(clock.Interpolation == 1 && clock.ConsecutiveOverloadFrames == 1, "Overload.");
            for (int i = 0; i < 14; i++)
            {
                clock.AdvanceTo(240);
            }
            Require(clock.CompletedTick == 60 && clock.ConsecutiveOverloadFrames == 0, "Recovery.");
            try
            {
                clock.AdvanceTo(239);
            }
            catch (ArgumentOutOfRangeException)
            {
                Require(clock.AdvanceTo(240) == 0, "Invalid time changed the clock.");
                return;
            }
            throw new InvalidOperationException("Clock accepted backwards time.");
        }
    }
}
