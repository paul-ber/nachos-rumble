using System;
using NachosRumble.Simulation;
using NachosRumble.Tests.EditMode;

internal static class Program
{
    private sealed class Counter : ISimulationStep
    {
        public long LastTick;

        public void Simulate(long tick) => LastTick = tick;
    }

    public static void Main()
    {
        ClockScenarios.Boundaries();
        MovementScenarios.Run();
        RunScenarios.Verify();
        Console.WriteLine("PASS: ordered pickups, timer, restart and personal best.");
        Console.WriteLine(
            "PASS: movement replay, low clearance, jump buffer, ledge grace, sprint and braking."
        );
        foreach (int fps in new[] { 60, 120, 144, 240 })
        {
            ClockScenarios.Replay(fps, false);
            ClockScenarios.Replay(fps, true);
            Console.WriteLine(
                $"PASS: {fps} FPS, 600 ticks and matching events with/without a 500 ms hitch."
            );
        }

        var counter = new Counter();
        var clock = new SimulationClock(counter, 240, 0);
        clock.AdvanceTo(4);
        long before = GC.GetAllocatedBytesForCurrentThread();
        for (int frame = 5; frame <= 240004; frame++)
        {
            clock.AdvanceTo(frame);
        }
        long allocated = GC.GetAllocatedBytesForCurrentThread() - before;
        if (allocated != 0 || counter.LastTick != 60001)
        {
            throw new InvalidOperationException(
                $"Last tick {counter.LastTick}, allocated {allocated} bytes."
            );
        }
        Console.WriteLine("PASS: 240000 clock updates with zero managed allocations.");
    }
}
