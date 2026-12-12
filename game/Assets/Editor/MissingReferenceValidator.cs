using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace NachosRumble.Editor
{
    public static class MissingReferenceValidator
    {
        [MenuItem("Nachos Rumble/Validation/Validate Missing References")]
        public static void ValidateAll()
        {
            List<string> issues = CollectIssues();

            if (issues.Count > 0)
            {
                foreach (string issue in issues)
                {
                    Debug.LogError($"[MissingReferenceValidator] {issue}");
                }

                if (Application.isBatchMode)
                {
                    EditorApplication.Exit(1);
                }

                return;
            }

            Debug.Log(
                "[MissingReferenceValidator] PASS: zero missing scripts or broken references found."
            );
        }

        public static List<string> CollectIssues()
        {
            var issues = new List<string>();
            ValidatePrefabs(issues);
            ValidateBuildScenes(issues);
            return issues;
        }

        private static void ValidatePrefabs(List<string> issues)
        {
            string[] prefabGuids = AssetDatabase.FindAssets("t:Prefab", new[] { "Assets" });
            foreach (string guid in prefabGuids)
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                GameObject prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
                if (prefab == null)
                {
                    issues.Add($"Unable to load prefab: {path}");
                    continue;
                }

                InspectHierarchy(prefab, path, issues);
            }
        }

        private static void ValidateBuildScenes(List<string> issues)
        {
            foreach (EditorBuildSettingsScene buildScene in EditorBuildSettings.scenes)
            {
                if (!buildScene.enabled)
                {
                    continue;
                }

                Scene scene = EditorSceneManager.OpenScene(buildScene.path, OpenSceneMode.Single);
                foreach (GameObject root in scene.GetRootGameObjects())
                {
                    InspectHierarchy(root, buildScene.path, issues);
                }
            }
        }

        private static void InspectHierarchy(
            GameObject root,
            string assetContext,
            List<string> issues
        )
        {
            foreach (Transform node in root.GetComponentsInChildren<Transform>(true))
            {
                Component[] components = node.GetComponents<Component>();
                for (int index = 0; index < components.Length; index++)
                {
                    Component component = components[index];
                    if (component == null)
                    {
                        issues.Add($"{assetContext}: missing script on '{node.name}'.");
                        continue;
                    }

                    var serializedObject = new SerializedObject(component);
                    SerializedProperty property = serializedObject.GetIterator();
                    while (property.NextVisible(true))
                    {
                        if (
                            property.propertyType == SerializedPropertyType.ObjectReference
                            && property.objectReferenceValue == null
                            && property.objectReferenceEntityIdValue != EntityId.None
                        )
                        {
                            issues.Add(
                                $"{assetContext}: missing object reference '{property.propertyPath}' on '{node.name}' ({component.GetType().Name})."
                            );
                        }
                    }
                }
            }
        }
    }
}
