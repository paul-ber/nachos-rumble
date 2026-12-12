using NUnit.Framework;

namespace NachosRumble.Tests.EditMode
{
    public sealed class SimulationClockTests
    {
        [TestCase(60)]
        [TestCase(120)]
        [TestCase(240)]
        [TestCase(144)]
        public void ReplaysAllCommandsWithAndWithoutHitch(int fps)
        {
            ClockScenarios.Replay(fps, false);
            ClockScenarios.Replay(fps, true);
        }

        [Test]
        public void HandlesTimeBoundariesAndDebt() => ClockScenarios.Boundaries();

        [Test]
        public void RunTracksPersonalBest() => RunScenarios.Verify();

        [Test]
        public void MovementIsStableAcrossFrameRates() => MovementScenarios.Run();
    }
}
