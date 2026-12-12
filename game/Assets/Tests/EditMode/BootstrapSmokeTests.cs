using NachosRumble.Core;
using NUnit.Framework;

namespace NachosRumble.Tests.EditMode
{
    public sealed class BootstrapSmokeTests
    {
        [Test]
        public void SimulationTickRate_IsValidPositiveRate()
        {
            Assert.That(BootstrapMetadata.SimulationTickRateHz, Is.EqualTo(60));
            Assert.That(
                BootstrapMetadata.IsValidTickRate(BootstrapMetadata.SimulationTickRateHz),
                Is.True
            );
        }

        [TestCase(0)]
        [TestCase(-1)]
        [TestCase(500)]
        public void SimulationTickRate_RejectsOutOfRangeValues(int tickRateHz)
        {
            Assert.That(BootstrapMetadata.IsValidTickRate(tickRateHz), Is.False);
        }
    }
}
