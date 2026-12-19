namespace NachosRumble.Presentation
{
    // Display frames may repeat the same completed tick at high refresh rates.
    public interface IFramePresenter
    {
        void Present(long completedTick, float interpolation);
    }
}
