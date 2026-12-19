using System.Linq;
using UnityEditor;
using UnityEngine;

namespace NachosRumble.Editor
{
    public sealed class AssetImportEnforcer : AssetPostprocessor
    {
        private const int DefaultMaxTextureSize = 2048;
        private const int UiMaxTextureSize = 1024;

        private void OnPreprocessAsset()
        {
            if (!assetPath.StartsWith("Assets/Analyzers/") || !assetPath.EndsWith(".dll"))
            {
                return;
            }

            if (assetImporter is PluginImporter pluginImporter)
            {
                pluginImporter.SetCompatibleWithAnyPlatform(false);
                pluginImporter.SetCompatibleWithEditor(false);
                pluginImporter.SetCompatibleWithPlatform(BuildTarget.StandaloneWindows64, false);
                pluginImporter.SetCompatibleWithPlatform(BuildTarget.StandaloneLinux64, false);
                pluginImporter.SetCompatibleWithPlatform(BuildTarget.StandaloneOSX, false);
                string[] labels = AssetDatabase.GetLabels(pluginImporter);
                if (!labels.Contains("RoslynAnalyzer"))
                {
                    AssetDatabase.SetLabels(
                        pluginImporter,
                        labels.Append("RoslynAnalyzer").ToArray()
                    );
                }
            }
        }

        private void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith("Assets/Art/"))
            {
                return;
            }

            var importer = (TextureImporter)assetImporter;
            importer.mipmapEnabled = !assetPath.StartsWith("Assets/Art/UI/");
            importer.maxTextureSize = assetPath.StartsWith("Assets/Art/UI/")
                ? UiMaxTextureSize
                : DefaultMaxTextureSize;
            importer.isReadable = false;
            importer.textureCompression = TextureImporterCompression.Compressed;
        }

        private void OnPreprocessModel()
        {
            if (!assetPath.StartsWith("Assets/Art/"))
            {
                return;
            }

            var importer = (ModelImporter)assetImporter;
            importer.importCameras = false;
            importer.importLights = false;
            importer.isReadable = false;
            importer.meshCompression = ModelImporterMeshCompression.Medium;
        }

        private void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith("Assets/Audio/"))
            {
                return;
            }

            var importer = (AudioImporter)assetImporter;
            AudioImporterSampleSettings settings = importer.defaultSampleSettings;
            bool isMusic = assetPath.StartsWith("Assets/Audio/Music/");
            settings.loadType = isMusic
                ? AudioClipLoadType.Streaming
                : AudioClipLoadType.DecompressOnLoad;
            settings.compressionFormat = AudioCompressionFormat.Vorbis;
            settings.quality = 0.7f;
            importer.defaultSampleSettings = settings;
            importer.forceToMono = !isMusic;
        }
    }
}
