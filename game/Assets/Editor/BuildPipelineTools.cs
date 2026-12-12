using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace NachosRumble.Editor
{
    public static class BuildPipelineTools
    {
        public static void VerifyCompile()
        {
            MissingReferenceValidator.ValidateAll();
            Debug.Log(
                "[BuildPipelineTools] PASS: compilation and missing-reference validation succeeded."
            );
        }

        public static void BuildWindows64() =>
            BuildPlayer(BuildTarget.StandaloneWindows64, "NachosRumble.exe");

        public static void BuildLinux64() =>
            BuildPlayer(BuildTarget.StandaloneLinux64, "NachosRumble.x86_64");

        public static void BuildMacOS() =>
            BuildPlayer(BuildTarget.StandaloneOSX, "NachosRumble.app");

        private static void BuildPlayer(BuildTarget target, string executableName)
        {
            MissingReferenceValidator.ValidateAll();

            string[] scenes = EditorBuildSettings
                .scenes.Where(scene => scene.enabled)
                .Select(scene => scene.path)
                .ToArray();

            if (scenes.Length == 0)
            {
                Debug.LogError("[BuildPipelineTools] No enabled scenes in EditorBuildSettings.");
                EditorApplication.Exit(1);
                return;
            }

            string outputDir = GetCommandLineArg("-customBuildPath")
                ?? Path.Combine("Builds", target.ToString());
            Directory.CreateDirectory(outputDir);
            string locationPath = Path.Combine(outputDir, executableName);

            var options = new BuildPlayerOptions
            {
                scenes = scenes,
                locationPathName = locationPath,
                target = target,
                options = BuildOptions.None,
            };

            BuildReport report = BuildPipeline.BuildPlayer(options);
            if (report.summary.result != BuildResult.Succeeded)
            {
                Debug.LogError(
                    $"[BuildPipelineTools] Build failed for {target}: {report.summary.result} ({report.summary.totalErrors} error(s))."
                );
                EditorApplication.Exit(1);
                return;
            }

            Debug.Log(
                $"[BuildPipelineTools] PASS: built {target} -> {locationPath} ({report.summary.totalSize} bytes)."
            );
        }

        private static string GetCommandLineArg(string flag)
        {
            string[] args = Environment.GetCommandLineArgs();
            for (int index = 0; index < args.Length - 1; index++)
            {
                if (string.Equals(args[index], flag, StringComparison.Ordinal))
                {
                    return args[index + 1];
                }
            }

            return null;
        }
    }
}
