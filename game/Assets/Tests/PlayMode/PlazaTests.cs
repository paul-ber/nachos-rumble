using System.Collections;
using NachosRumble.Presentation;
using NachosRumble.Simulation;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using UnityEngine.UIElements;

namespace NachosRumble.Tests.PlayMode
{
    public sealed class PlazaTests
    {
        [UnityTest]
        public IEnumerator GeneratedSceneStartsAndTheCourseIsTraversable()
        {
            yield return SceneManager.LoadSceneAsync("Bootstrap", LoadSceneMode.Additive);
            yield return null;
            var scene = SceneManager.GetSceneByName("Bootstrap");
            try
            {
                var root = System.Array.Find(scene.GetRootGameObjects(), obj =>
                    obj.name == "Bootstrap"
                );
                Assert.That(root, Is.Not.Null);
                Assert.That(root.transform.Find("Golden nacho"), Is.Not.Null);
                Assert.That(root.transform.Find("Sprint HUD"), Is.Not.Null);
                var hud = root
                    .transform.Find("Sprint HUD")
                    .GetComponent<UIDocument>()
                    .rootVisualElement;
                yield return null;
                var controls = hud.Q<Label>("movement-keys");
                var shortcuts = hud.Q<Label>("view-keys");
                Assert.That(controls.text, Does.Contain("SHIFT"));
                Assert.That(shortcuts.text, Does.Contain("Shoulder"));
                if (SystemInfo.graphicsDeviceType != GraphicsDeviceType.Null)
                {
                    Assert.That(controls.worldBound.height, Is.GreaterThan(0));
                    Assert.That(
                        shortcuts.worldBound.yMax,
                        Is.LessThanOrEqualTo(hud.worldBound.yMax)
                    );
                    Assert.That(
                        controls.worldBound.yMax,
                        Is.LessThanOrEqualTo(shortcuts.worldBound.yMin + 1)
                    );
                    Assert.That(
                        hud.Q<Label>("cue").worldBound.Overlaps(hud.Q<Label>("count").worldBound),
                        Is.False
                    );
                    Assert.That(
                        hud.Q<Label>("cue").worldBound.Overlaps(hud.Q<Label>("timer").worldBound),
                        Is.False
                    );
                }
                var host = root.transform.Find("Player capsule").gameObject;
                var capsule = host.GetComponent<CharacterController>();
                Assert.That(capsule, Is.Not.Null);
                var before = host.transform.position;
                for (int i = 0; i < 124; i++)
                    capsule.Move(new Vector3(0, -0.04f, 0.1f));
                Assert.That(host.transform.position.z - before.z, Is.GreaterThan(11f));
                Assert.That(
                    host.transform.position.y,
                    Is.GreaterThan(1.1f),
                    "Stairs must lead up to the stage."
                );
            }
            finally
            {
                SceneManager.UnloadSceneAsync(scene);
            }
            yield return null;
        }

        [Test]
        public void AvatarGivesWayToTheChipAndReturnsWhenClear()
        {
            var model = GameObject.CreatePrimitive(PrimitiveType.Cube);
            model.layer = 2;
            var renderer = model.GetComponent<Renderer>();
            var camera = new GameObject("View").AddComponent<Camera>();
            try
            {
                var view = new RunnerView(camera, model.transform, new ViewProfile());
                var feet = new Vector3(200, 0, 0);
                view.Present(feet, 1.85f, 1);
                var behind = feet + (feet - camera.transform.position);
                view.Present(feet, 1.85f, 1, behind);
                Assert.That(renderer.shadowCastingMode, Is.EqualTo(ShadowCastingMode.ShadowsOnly));
                view.Present(feet, 1.85f, 1, feet + Vector3.right * 8);
                Assert.That(renderer.shadowCastingMode, Is.EqualTo(ShadowCastingMode.On));
            }
            finally
            {
                Object.Destroy(model);
                Object.Destroy(camera.gameObject);
            }
        }

        [UnityTest]
        public IEnumerator ViewSwitchesRespectWallsAndDoNotMoveThePlayer()
        {
            var player = new GameObject("Test capsule");
            var model = new GameObject("Test model");
            var camera = new GameObject("Test camera").AddComponent<Camera>();
            var wall = GameObject.CreatePrimitive(PrimitiveType.Cube);
            try
            {
                var body = new RunnerBody(player, new MovementProfile());
                var view = new RunnerView(camera, model.transform, new ViewProfile());
                var start = new Vector3(100, 0, 0);
                body.Teleport(start);
                wall.transform.position = start + new Vector3(0, 1.5f, -1.6f);
                wall.transform.localScale = new Vector3(6, 3, 0.2f);
                Physics.SyncTransforms();
                for (int i = 0; i < 100; i++)
                {
                    body.Sweep(0.001f, 0, 0, false);
                    var feet = player.transform.position;
                    view.Look(Vector2.zero, true, i % 3 == 0);
                    view.Present(feet, 1.85f, 0.5f);
                    Assert.That(player.transform.position, Is.EqualTo(feet));
                    Assert.That(camera.transform.position.z, Is.GreaterThan(-1.45f));
                    if (!view.ThirdPerson)
                    {
                        Assert.That(model.activeSelf, Is.False);
                        Assert.That(camera.transform.position.z, Is.EqualTo(feet.z).Within(0.001f));
                    }
                }
            }
            finally
            {
                Object.Destroy(player);
                Object.Destroy(model);
                Object.Destroy(camera.gameObject);
                Object.Destroy(wall);
            }
            yield return null;
        }
    }
}
