namespace NachosRumble.Simulation
{
    // Ticks are one-based within a match. The same method runs for prediction and replay.
    public interface ISimulationStep
    {
        void Simulate(long tick);
    }
}
