using System.Collections.Generic;
using NachosRumble.Editor;
using NUnit.Framework;

namespace NachosRumble.Tests.EditMode
{
    public sealed class MissingReferenceTests
    {
        [Test]
        public void AllPrefabsAndBuildScenes_HaveZeroMissingReferences()
        {
            List<string> issues = MissingReferenceValidator.CollectIssues();
            Assert.That(issues, Is.Empty, string.Join("\n", issues));
        }
    }
}
