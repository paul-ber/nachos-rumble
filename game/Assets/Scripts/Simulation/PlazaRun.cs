using System;

namespace NachosRumble.Simulation
{
    public sealed class PlazaRun
    {
        public int Next { get; private set; }
        public long Elapsed { get; private set; }
        public long Best { get; private set; }
        public bool Finished => Next == count;
        public bool Running => started && !Finished;
        public bool Record { get; private set; }
        private readonly int count;
        private long start;
        private bool started;

        public PlazaRun(int checkpoints)
        {
            if (checkpoints <= 0)
            {
                throw new ArgumentOutOfRangeException(nameof(checkpoints));
            }
            count = checkpoints;
        }

        public void Restart()
        {
            Next = 0;
            Elapsed = 0;
            started = Record = false;
        }

        public void Step(long tick, bool moving, int touching)
        {
            if (Finished || (!started && !moving))
                return;
            if (!started)
            {
                started = true;
                start = tick;
            }
            Elapsed = tick - start + 1;
            if (touching != Next)
                return;
            Next++;
            if (Finished && (Best == 0 || Elapsed < Best))
            {
                Best = Elapsed;
                Record = true;
            }
        }
    }
}
