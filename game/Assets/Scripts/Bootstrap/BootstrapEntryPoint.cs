using NachosRumble.Core;
using UnityEngine;

namespace NachosRumble.Bootstrap
{
    public sealed class BootstrapEntryPoint : MonoBehaviour
    {
        private void Awake()
        {
            Debug.Log(
                $"[Bootstrap] {BootstrapMetadata.ProjectName} initialized (tick={BootstrapMetadata.SimulationTickRateHz}Hz)."
            );
        }
    }
}
