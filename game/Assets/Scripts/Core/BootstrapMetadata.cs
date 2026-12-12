namespace NachosRumble.Core
{
    public static class BootstrapMetadata
    {
        public const string ProjectName = "Nachos Rumble 2";
        public const int SimulationTickRateHz = 60;

        public static bool IsValidTickRate(int tickRateHz) => tickRateHz > 0 && tickRateHz <= 240;
    }
}
