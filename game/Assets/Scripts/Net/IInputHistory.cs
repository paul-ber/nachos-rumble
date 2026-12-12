namespace NachosRumble.Net
{
    // Keep transport packets out of the simulation. A missing tick is distinct from zero input.
    public interface IInputHistory<TInput>
        where TInput : struct
    {
        bool TryGet(int playerSlot, long tick, out TInput input);
    }
}
