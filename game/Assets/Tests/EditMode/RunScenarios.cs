using System;
using NachosRumble.Simulation;

namespace NachosRumble.Tests.EditMode
{
    public static class RunScenarios
    {
        public static void Verify()
        {
            var run = new PlazaRun(3);
            run.Step(1, false, 0);
            run.Step(50, true, 1);
            if (run.Next != 0 || run.Elapsed != 1)
                throw new InvalidOperationException("Early start or skipped marker.");
            run.Step(51, false, 0);
            run.Step(52, false, 0);
            run.Step(53, true, 1);
            run.Step(55, true, 2);
            run.Step(60, true, 2);
            if (!run.Finished || !run.Record || run.Best != 6 || run.Elapsed != 6)
                throw new InvalidOperationException("Finish time changed.");
            run.Restart();
            for (int i = 0; i < 3; i++)
                run.Step(100 + 4 * i, true, i);
            if (run.Best != 6 || run.Record || run.Elapsed != 9)
                throw new InvalidOperationException("Slower run replaced best.");
            run.Restart();
            for (int i = 0; i < 3; i++)
                run.Step(200 + i, true, i);
            if (!run.Record || run.Best != 3)
                throw new InvalidOperationException("Faster run missed.");
        }
    }
}
