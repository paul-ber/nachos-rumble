using System.IO;
using NachosRumble.Bootstrap;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.VersionControl;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

namespace NachosRumble.Editor
{
    public static class BootstrapSceneGenerator
    {
        private const string ScenesFolder = "Assets/Scenes";
        private const string BootstrapScenePath = "Assets/Scenes/Bootstrap.unity";

        [MenuItem("Nachos Rumble/Bootstrap/Generate Bootstrap Scene & Project Settings")]
        public static void GenerateAll()
        {
            ConfigureProjectSettings();
            ConfigureRendering();
            GenerateBootstrapScene();
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();

            EditorBuildSettingsScene[] scenes = EditorBuildSettings.scenes;
            if (
                scenes.Length != 1
                || !scenes[0].enabled
                || scenes[0].path != BootstrapScenePath
                || AssetDatabase.LoadAssetAtPath<SceneAsset>(BootstrapScenePath) == null
            )
            {
                throw new System.InvalidOperationException("Expected one enabled Bootstrap scene.");
            }
            Debug.Log(
                "[BootstrapSceneGenerator] Completed project settings and Bootstrap.unity generation."
            );
        }

        private static void ConfigureRendering()
        {
            const string folder = "Assets/Settings";
            const string rendererPath = folder + "/PlazaRenderer.asset";
            const string pipelinePath = folder + "/PlazaPipeline.asset";
            if (!AssetDatabase.IsValidFolder(folder))
                AssetDatabase.CreateFolder("Assets", "Settings");
            var renderer = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(rendererPath);
            if (!renderer)
            {
                renderer = ScriptableObject.CreateInstance<UniversalRendererData>();
                AssetDatabase.CreateAsset(renderer, rendererPath);
            }
            var pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(
                pipelinePath
            );
            if (!pipeline)
            {
                pipeline = UniversalRenderPipelineAsset.Create(renderer);
                pipeline.shadowDistance = 44f;
                pipeline.msaaSampleCount = 2;
                pipeline.supportsHDR = false;
                AssetDatabase.CreateAsset(pipeline, pipelinePath);
            }
            PlayerSettings.colorSpace = ColorSpace.Linear;
            GraphicsSettings.defaultRenderPipeline = pipeline;
            QualitySettings.renderPipeline = pipeline;
            if (GraphicsSettings.currentRenderPipeline != pipeline)
                throw new System.InvalidOperationException("Plaza URP asset was not assigned.");
        }

        private static void ConfigureProjectSettings()
        {
            EditorSettings.serializationMode = SerializationMode.ForceText;
            VersionControlSettings.mode = "Visible Meta Files";
            PlayerSettings.companyName = "NachosRumble";
            PlayerSettings.productName = "Nachos Rumble 2";
            PlayerSettings.runInBackground = true;
        }

        private static void GenerateBootstrapScene()
        {
            if (!Directory.Exists(ScenesFolder))
            {
                AssetDatabase.CreateFolder("Assets", "Scenes");
            }

            Scene scene = EditorSceneManager.NewScene(
                NewSceneSetup.EmptyScene,
                NewSceneMode.Single
            );

            var bootstrapObject = new GameObject("Bootstrap");
            var entry = bootstrapObject.AddComponent<BootstrapEntryPoint>();

            var cameraObject = new GameObject("Main Camera");
            cameraObject.tag = "MainCamera";
            var camera = cameraObject.AddComponent<Camera>();
            cameraObject.AddComponent<AudioListener>();
            var controls = AssetDatabase.LoadAssetAtPath<InputActionAsset>(
                "Assets/Controls/Plaza.inputactions"
            );
            var avatar = AssetDatabase.LoadAssetAtPath<GameObject>(
                "Assets/Art/Characters/Original/Player.fbx"
            );
            if (controls == null || avatar == null)
            {
                throw new IOException(
                    "Missing Plaza actions or original Player.fbx. Check the import log and LFS."
                );
            }
            entry.Configure(camera, controls, avatar);

            if (!EditorSceneManager.SaveScene(scene, BootstrapScenePath))
            {
                throw new IOException("Unity could not save the bootstrap scene.");
            }
            EditorBuildSettings.scenes = new[]
            {
                new EditorBuildSettingsScene(BootstrapScenePath, true),
            };
        }
    }
}
