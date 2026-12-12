using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace NachosRumble.Presentation
{
    public sealed class Plaza
    {
        public static readonly Vector3 Spawn = new Vector3(0, 0.08f, -11);
        private static readonly Vector3[] Waypoints =
        {
            new Vector3(0, 1, -6.4f),
            new Vector3(0, 2.32f, 1.5f),
            new Vector3(0, 1, 10),
            new Vector3(9, 1, 10),
            new Vector3(9, 1, -2.5f),
            new Vector3(7, 1, -10),
        };
        public int Count => Waypoints.Length;

        public Vector3 Target(int index) => Waypoints[index];

        private const int Tile = 0xB64834,
            Cream = 0xFFF0C2,
            Jade = 0x158880,
            Gold = 0xFFB525;
        private const int Pink = 0xE84E72,
            Pool = 0x3BD6D0,
            Ink = 0x322139;
        private readonly Dictionary<int, Material> paints = new Dictionary<int, Material>();
        private readonly Transform root;
        private readonly Shader shader;
        private readonly Transform prize;
        private readonly Mesh chip;
        private readonly Light sun;

        public Plaza(Transform root, Camera camera)
        {
            this.root = root;
            shader =
                GraphicsSettings.currentRenderPipeline != null
                    ? Shader.Find("Universal Render Pipeline/Lit")
                    : Shader.Find("Standard");
            if (shader == null)
                shader = Shader.Find("Hidden/InternalErrorShader");
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = Tint(0x76D9EA);
            RenderSettings.ambientMode = AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(0.72f, 0.67f, 0.72f);
            var lightObject = new GameObject("Afternoon");
            lightObject.transform.SetParent(root, false);
            lightObject.transform.rotation = Quaternion.Euler(48, -37, 0);
            sun = lightObject.AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.shadows = LightShadows.Soft;
            sun.color = Tint(0xFFE3B2);
            sun.intensity = 1.25f;

            Box("Plaza", 0, -0.3f, 0, 34, 0.6f, 34, 0xE7AF71);
            Box("Walk", 0, 0.006f, 0, 4.6f, 0.01f, 30, 0xF2C88B, false);
            for (int i = 0; i < 6; i++)
            {
                float h = (i + 1) * 0.22f;
                Box("Stair", 0, h / 2, -3.75f + 0.5f * i, 4, h, 0.5f, i % 2 == 0 ? Tile : 0xD9653E);
            }
            Box("Bandstand", 0, 0.66f, 1.5f, 5, 1.32f, 5, Jade);
            Box("Bandstand trim", 0, 1.30f, 1.5f, 5.06f, 0.06f, 5.06f, Cream, false);
            Box("Slide under", 4.5f, 1.89f, 10, 2.5f, 1f, 5.2f, Jade);
            for (int sign = -1; sign <= 1; sign += 2)
            {
                Box("Arch post", 4.5f, 0.7f, 10 + sign * 2.4f, 2.5f, 1.4f, 0.4f, Tile);
                Box("Pillar", 2.5f * sign, 2.8f, 3.65f, 0.38f, 3.2f, 0.38f, Tile);
            }
            Box("Jump rail", 9, 0.37f, 3, 6, 0.74f, 0.45f, Pink);
            Box("Rail cap", 9, 0.75f, 3, 6.04f, 0.06f, 0.5f, Cream, false);
            for (int i = 0; i < 5; i++)
            {
                Box("Paving", 9, 0.007f, 6 - 2 * i, 1.2f, 0.01f, 0.46f, Cream, false);
            }
            Box("Fountain", -8, 0.44f, 3, 5, 0.88f, 5, Tile);
            Box("Water", -8, 0.9f, 3, 4.6f, 0.06f, 4.6f, Pool, false);
            Box("Fountain column", -8, 1.65f, 3, 0.8f, 1.55f, 0.8f, Jade);
            Box("Basin", -8, 2.4f, 3, 2, 0.25f, 2, Cream);

            int[] hues = { 0xE5704D, Gold, 0x2AB6AA, 0xEC7791, 0xEA9648 };
            for (int side = 0; side < 4; side++)
            {
                var group = new GameObject("Mercado").transform;
                group.SetParent(root, false);
                for (int i = 0; i < 5; i++)
                {
                    float x = (i - 2) * 6.6f;
                    float h = 4.5f + ((i * 7 + side * 3) % 5) * 0.76f;
                    int color = hues[(i + side) % hues.Length];
                    Block(x, h / 2, 16.5f, 6.6f, h, 3.1f, color, true);
                    Block(x, h, 16.5f, 6.7f, 0.26f, 3.5f, Cream);
                    Block(x, 1.25f, 14.91f, 1.65f, 2.5f, 0.14f, Ink);
                    Block(x, 2.65f, 14.5f, 3.4f, 0.18f, 1.1f, Tile);
                    Block(x - 2.1f, 3.55f, 14.9f, 1.05f, 1.15f, 0.14f, Ink);
                    Block(x - 2.1f, 2.94f, 14.82f, 1.3f, 0.15f, 0.32f, Cream);
                    if (i % 2 == 0)
                    {
                        Block(x + 2, 0.36f, 13.6f, 1, 0.72f, 1, Tile, true);
                        Block(x + 2, 1.4f, 13.6f, 0.52f, 1.65f, 0.48f, 0x278560);
                        Block(x + 2.36f, 1.4f, 13.6f, 0.8f, 0.32f, 0.32f, 0x328F59);
                        Block(x + 2.66f, 1.64f, 13.6f, 0.28f, 0.65f, 0.32f, 0x328F59);
                    }
                }
                group.localRotation = Quaternion.Euler(0, side * 90, 0);
                void Block(
                    float x,
                    float y,
                    float z,
                    float w,
                    float h,
                    float d,
                    int color,
                    bool solid = false
                )
                {
                    Box("Stucco", x, y, z, w, h, d, color, solid).SetParent(group, false);
                }
            }

            foreach (int lane in new[] { -8, 4, 12 })
            {
                for (int i = -10; i <= 10; i++)
                {
                    float y = 5.15f + i * i * 0.015f;
                    var flag = Box(
                        "Papel picado",
                        i * 1.45f,
                        y,
                        lane,
                        0.92f,
                        0.84f,
                        0.035f,
                        hues[(i + 10) % 5],
                        false
                    );
                    flag.localRotation = Quaternion.Euler(9, 0, i * 1.2f);
                    Box(
                        "Cord",
                        i * 1.45f,
                        y + 0.44f,
                        lane,
                        1.49f,
                        0.035f,
                        0.035f,
                        Ink,
                        false
                    ).localRotation = Quaternion.Euler(0, 0, i * 1.2f);
                }
            }

            prize = new GameObject("Golden nacho").transform;
            prize.SetParent(root, false);
            chip = BuildChip();
            prize.gameObject.AddComponent<MeshFilter>().sharedMesh = chip;
            prize.gameObject.AddComponent<MeshRenderer>().sharedMaterial = Paint(0xFFCF33);
            foreach (int face in new[] { -1, 1 })
            {
                foreach (
                    Vector2 dot in new[]
                    {
                        new Vector2(-0.2f, -0.15f),
                        new Vector2(0.14f, -0.22f),
                        new Vector2(0, 0.19f),
                    }
                )
                {
                    Box("Toast", dot.x, dot.y, 0.068f * face, 0.09f, 0.075f, 0.02f, Tile, false)
                        .SetParent(prize, false);
                }
            }
            Physics.SyncTransforms();
        }

        private static Mesh BuildChip()
        {
            var mesh = new Mesh { name = "Tortilla" };
            mesh.vertices = new[]
            {
                new Vector3(-0.58f, -0.38f, -0.065f),
                new Vector3(0, 0.64f, -0.065f),
                new Vector3(0.58f, -0.38f, -0.065f),
                new Vector3(-0.58f, -0.38f, 0.065f),
                new Vector3(0, 0.64f, 0.065f),
                new Vector3(0.58f, -0.38f, 0.065f),
            };
            mesh.triangles = new[]
            {
                0,
                1,
                2,
                3,
                5,
                4,
                0,
                3,
                4,
                0,
                4,
                1,
                1,
                4,
                5,
                1,
                5,
                2,
                2,
                5,
                3,
                2,
                3,
                0,
            };
            mesh.RecalculateNormals();
            return mesh;
        }

        public void Animate(int next, float time)
        {
            if (next >= Count)
            {
                if (prize.gameObject.activeSelf)
                    prize.gameObject.SetActive(false);
                return;
            }
            if (!prize.gameObject.activeSelf)
                prize.gameObject.SetActive(true);
            prize.SetPositionAndRotation(
                Waypoints[next] + Vector3.up * (0.12f * Mathf.Sin(time * 3f)),
                Quaternion.Euler(0, time * 90, -12)
            );
        }

        private static Color Tint(int rgb) =>
            new Color32((byte)(rgb >> 16), (byte)(rgb >> 8), (byte)rgb, 255);

        private Material Paint(int rgb)
        {
            if (paints.TryGetValue(rgb, out var existing))
                return existing;
            var mat = new Material(shader) { color = Tint(rgb), enableInstancing = true };
            if (mat.HasProperty("_Smoothness"))
                mat.SetFloat("_Smoothness", 0.08f);
            if (mat.HasProperty("_Glossiness"))
                mat.SetFloat("_Glossiness", 0.08f);
            paints.Add(rgb, mat);
            return mat;
        }

        private Transform Box(
            string name,
            float x,
            float y,
            float z,
            float w,
            float h,
            float d,
            int rgb,
            bool solid = true
        )
        {
            var box = GameObject.CreatePrimitive(PrimitiveType.Cube);
            box.name = name;
            box.transform.SetParent(root, false);
            box.transform.localPosition = new Vector3(x, y, z);
            box.transform.localScale = new Vector3(w, h, d);
            box.GetComponent<MeshRenderer>().sharedMaterial = Paint(rgb);
            if (!solid)
                box.GetComponent<BoxCollider>().enabled = false;
            return box.transform;
        }

        public Transform MakeRunner(GameObject original)
        {
            var pivot = new GameObject("Runner").transform;
            pivot.SetParent(root, false);
            var visual = Object.Instantiate(original, pivot, false);
            var renderers = visual.GetComponentsInChildren<Renderer>();
            if (renderers.Length == 0)
                throw new System.InvalidOperationException("Player.fbx has no renderer.");
            Bounds bounds = renderers[0].bounds;
            foreach (var renderer in renderers)
            {
                bounds.Encapsulate(renderer.bounds);
                var slots = renderer.sharedMaterials;
                for (int i = 0; i < slots.Length; i++)
                {
                    string key = slots[i] == null ? "" : slots[i].name.ToLowerInvariant();
                    int color =
                        key.Contains("skin") ? 0xBE7447
                        : key.Contains("line") ? Pink
                        : key.Contains("hat") ? Gold
                        : key.Contains("shirt") ? Jade
                        : Ink;
                    slots[i] = Paint(color);
                }
                renderer.sharedMaterials = slots;
            }
            float factor = 1.85f / Mathf.Max(0.01f, bounds.size.y);
            visual.transform.localScale *= factor;
            visual.transform.localPosition -=
                new Vector3(bounds.center.x, bounds.min.y, bounds.center.z) * factor;
            return pivot;
        }

        public void Dispose()
        {
            Object.Destroy(chip);
            foreach (var paint in paints.Values)
                Object.Destroy(paint);
        }
    }
}
