using System.Collections;
using NachosRumble.Presentation;
using NachosRumble.Simulation;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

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
