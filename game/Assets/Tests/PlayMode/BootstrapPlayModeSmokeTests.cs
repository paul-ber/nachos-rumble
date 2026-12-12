using System.Collections;
using NachosRumble.Bootstrap;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

namespace NachosRumble.Tests.PlayMode
{
    public sealed class BootstrapPlayModeSmokeTests
    {
        [UnityTest]
        public IEnumerator BootstrapEntryPoint_InitializesWithoutError()
        {
            var host = new GameObject("BootstrapTestHost");
            BootstrapEntryPoint entryPoint = host.AddComponent<BootstrapEntryPoint>();
            yield return null;
            Assert.That(entryPoint, Is.Not.Null);
            Object.Destroy(host);
        }
    }
}
