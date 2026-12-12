using NachosRumble.Core;
using NUnit.Framework;
using UnityEditor;
using UnityEngine.Rendering;

namespace NachosRumble.Tests.EditMode
{
    public sealed class BootstrapSmokeTests
    {
        [Test]
        public void SimulationTickRate_IsValidPositiveRate()
        {
            Assert.That(BootstrapMetadata.SimulationTickRateHz, Is.EqualTo(60));
            Assert.That(
                BootstrapMetadata.IsValidTickRate(BootstrapMetadata.SimulationTickRateHz),
                Is.True
            );
        }

        [Test]
        public void BootstrapIsTheOnlyEnabledScene()
        {
            EditorBuildSettingsScene[] scenes = EditorBuildSettings.scenes;
            Assert.That(scenes, Has.Length.EqualTo(1));
            Assert.That(scenes[0].enabled, Is.True);
            Assert.That(scenes[0].path, Is.EqualTo("Assets/Scenes/Bootstrap.unity"));
            Assert.That(AssetDatabase.LoadAssetAtPath<SceneAsset>(scenes[0].path), Is.Not.Null);
        }

        [Test]
        public void AnalyzerIsLabeledAndExcludedFromPlayers()
        {
            const string path = "Assets/Analyzers/Microsoft.Unity.Analyzers.dll";
            var importer = AssetImporter.GetAtPath(path) as PluginImporter;
            Assert.That(importer, Is.Not.Null);
            Assert.That(AssetDatabase.GetLabels(importer), Does.Contain("RoslynAnalyzer"));
            Assert.That(importer.GetCompatibleWithAnyPlatform(), Is.False);
            Assert.That(importer.GetCompatibleWithEditor(), Is.False);
            foreach (
                var platform in new[]
                {
                    BuildTarget.StandaloneWindows64,
                    BuildTarget.StandaloneLinux64,
                    BuildTarget.StandaloneOSX,
                }
            )
            {
                Assert.That(importer.GetCompatibleWithPlatform(platform), Is.False);
            }
        }

        [Test]
        public void GeneratedPipelineIsActive()
        {
            var active = GraphicsSettings.currentRenderPipeline;
            Assert.That(active, Is.Not.Null);
            Assert.That(active, Is.EqualTo(GraphicsSettings.defaultRenderPipeline));
            Assert.That(
                AssetDatabase.GetAssetPath(active),
                Is.EqualTo("Assets/Settings/PlazaPipeline.asset")
            );
            Assert.That(
                active.defaultMaterial.shader.name,
                Does.StartWith("Universal Render Pipeline/")
            );
        }

        [TestCase(0)]
        [TestCase(-1)]
        [TestCase(500)]
        public void SimulationTickRate_RejectsOutOfRangeValues(int tickRateHz)
        {
            Assert.That(BootstrapMetadata.IsValidTickRate(tickRateHz), Is.False);
        }
    }
}
