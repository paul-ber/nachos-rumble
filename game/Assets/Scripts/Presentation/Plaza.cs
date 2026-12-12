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
        public Vector3 ChipCenter => prize.position;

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
        private readonly List<Mesh> scenery = new List<Mesh>();
        private readonly Dictionary<float, Mesh> profiles = new Dictionary<float, Mesh>();

        public Plaza(Transform root, Camera camera)
        {
            this.root = root;
            var pipeline = GraphicsSettings.currentRenderPipeline;
            if (!pipeline || !pipeline.defaultMaterial)
                throw new System.InvalidOperationException(
                    "Generate the Plaza URP settings before playing."
                );
            shader = pipeline.defaultMaterial.shader;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = Tint(0x52BDE0);
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = Tint(0x869CCA);
            RenderSettings.ambientEquatorColor = Tint(0x735E84);
            RenderSettings.ambientGroundColor = Tint(0x633B45);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogStartDistance = 22f;
            RenderSettings.fogEndDistance = 78f;
            RenderSettings.fogColor = Tint(0xFFD2A2);
            var lightObject = new GameObject("Afternoon");
            lightObject.transform.SetParent(root, false);
            lightObject.transform.rotation = Quaternion.Euler(42, -32, 0);
            sun = lightObject.AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.shadows = LightShadows.Soft;
            sun.color = Tint(0xFFE5BC);
            sun.intensity = 1.08f;
            sun.shadowStrength = 0.82f;
            RenderSettings.sun = sun;

            Box("Plaza", 0, -0.3f, 0, 34, 0.6f, 34, 0xD09364);
            Box("Walk", 0, 0.006f, 0, 4.6f, 0.01f, 30, 0xE6B57C, false);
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
                Box("Pillar", 2.5f * sign, 3.5f, 3.65f, 0.38f, 4.6f, 0.38f, Tile);
            }
            Box("Jump rail", 9, 0.37f, 3, 6, 0.74f, 0.45f, Pink);
            Box("Rail cap", 9, 0.75f, 3, 6.04f, 0.06f, 0.5f, Cream, false);
            for (int i = 0; i < 5; i++)
            {
                Box("Paving", 9, 0.007f, 6 - 2 * i, 1.2f, 0.01f, 0.46f, Cream, false);
            }
            // The tiled well is a twelve-sided landmark on the west side.
            Round(root, -8, 0.42f, 3, 2.55f, 0.84f, 0.93f, Tile);
            Round(root, -8, 0.84f, 3, 2.58f, 0.22f, 1, Cream);
            Round(root, -8, 0.95f, 3, 2.23f, 0.06f, 1, Pool);
            Round(root, -8, 1.66f, 3, 0.47f, 1.45f, 0.62f, Jade);
            Round(root, -8, 2.28f, 3, 0.5f, 0.38f, 2.1f, Cream);
            Round(root, -8, 2.5f, 3, 0.98f, 0.08f, 1, Pool);
            var poolWall = new GameObject("Fountain");
            poolWall.transform.SetParent(root, false);
            poolWall.transform.localPosition = new Vector3(-8, 0.48f, 3);
            var poolCollider = poolWall.AddComponent<BoxCollider>();
            poolCollider.size = new Vector3(4.4f, 0.96f, 4.4f);

            // Keep the canopy high enough for the shoulder camera and block it from entering the roof.
            var canopy = new GameObject("Canopy");
            canopy.transform.SetParent(root, false);
            canopy.transform.localPosition = new Vector3(0, 5.80f, 2.1f);
            canopy.AddComponent<BoxCollider>().size = new Vector3(6, 0.20f, 6);
            Round(root, 0, 6.37f, 2.1f, 3.8f, 1.15f, 0.24f, Tile);
            Round(root, 0, 5.78f, 2.1f, 3.82f, 0.14f, 1, Gold);
            Round(root, 0, 7.07f, 2.1f, 0.39f, 0.41f, 0.07f, Jade);
            foreach (int sign in new[] { -1, 1 })
            {
                Round(root, sign * 2.5f, 5.48f, 3.65f, 0.32f, 0.6f, 1.65f, Cream);
                Round(root, sign * 2.5f, 1.52f, 3.65f, 0.36f, 0.42f, 0.8f, Gold);
            }

            int[] hues = { 0xE5704D, Gold, 0x2AB6AA, 0xEC7791, 0xEA9648 };
            for (int side = 0; side < 4; side++)
            {
                var group = new GameObject("Mercado").transform;
                group.SetParent(root, false);
                for (int ridge = -3; ridge <= 3; ridge++)
                {
                    float height = 13 + ((side * 11 + ridge * ridge * 5) % 9);
                    Round(
                        group,
                        ridge * 14,
                        height / 2,
                        41 + 3 * (ridge % 2),
                        13,
                        height,
                        0.14f,
                        ridge % 2 == 0 ? 0x93576C : 0xAF6571
                    );
                }
                for (int i = 0; i < 5; i++)
                {
                    float x = (i - 2) * 6.6f;
                    float h = 4.5f + ((i * 7 + side * 3) % 5) * 0.76f;
                    int color = hues[(i + side) % hues.Length];
                    Block(x, h / 2, 16.5f, 6.6f, h, 3.1f, color, true);
                    Block(x, h, 16.5f, 6.7f, 0.26f, 3.5f, Cream);
                    Block(x, h - 0.28f, 14.9f, 6.6f, 0.15f, 0.16f, Tile);
                    Block(x, 1, 14.87f, 1.85f, 2, 0.2f, Cream);
                    Block(x, 0.99f, 14.79f, 1.52f, 2, 0.09f, Ink);
                    Disc(group, x, 2, 14.87f, 0.92f, Cream);
                    Disc(group, x, 2, 14.79f, 0.75f, Ink);
                    Block(x, 1.12f, 14.69f, 0.045f, 2.2f, 0.05f, Tile);
                    Disc(group, x + 0.52f, 1.14f, 14.66f, 0.085f, Gold);
                    if ((i + side) % 2 == 0)
                    {
                        for (int stripe = -3; stripe <= 3; stripe++)
                        {
                            int fabric =
                                stripe % 2 == 0 ? Cream
                                : side % 2 == 0 ? Jade
                                : Tile;
                            var shade = Box(
                                "Awning",
                                x + stripe * 0.48f,
                                3.08f,
                                14.27f,
                                0.48f,
                                0.10f,
                                1.38f,
                                fabric,
                                false
                            );
                            shade.SetParent(group, false);
                            shade.localRotation = Quaternion.Euler(-19, 0, 0);
                            Block(x + stripe * 0.48f, 2.77f, 13.62f, 0.48f, 0.22f, 0.1f, fabric);
                        }
                    }
                    else
                    {
                        Block(x, 3.32f, 14.6f, 3.1f, 0.17f, 0.82f, Tile);
                        Block(x, 3.86f, 14.24f, 3.1f, 0.11f, 0.1f, Ink);
                        for (int spindle = -4; spindle <= 4; spindle++)
                            Block(x + spindle * 0.36f, 3.6f, 14.24f, 0.07f, 0.53f, 0.07f, Ink);
                    }
                    Block(x - 2.1f, 3.55f, 14.9f, 1.05f, 1.15f, 0.14f, Ink);
                    Block(x - 2.1f, 2.94f, 14.82f, 1.3f, 0.15f, 0.32f, Cream);
                    Block(x - 2.1f, 3.55f, 14.79f, 0.06f, 1.15f, 0.07f, Cream);
                    if (i % 2 == 0)
                    {
                        float pot = x + 2;
                        Round(group, pot, 0.35f, 13.6f, 0.4f, 0.7f, 1.4f, Tile);
                        Round(group, pot, 0.7f, 13.6f, 0.61f, 0.16f, 1, Cream);
                        Round(group, pot, 1.43f, 13.6f, 0.27f, 1.52f, 0.83f, 0x278560);
                        Round(group, pot, 2.29f, 13.6f, 0.22f, 0.2f, 0.4f, 0x278560);
                        Round(group, pot, 2.47f, 13.6f, 0.08f, 0.2f, 1.7f, Pink);
                        Round(
                            group,
                            pot + 0.33f,
                            1.38f,
                            13.6f,
                            0.18f,
                            0.62f,
                            1,
                            0x328F59
                        ).localRotation = Quaternion.Euler(0, 0, -67);
                        Round(group, pot + 0.59f, 1.7f, 13.6f, 0.18f, 0.6f, 0.68f, 0x328F59);
                        var planter = new GameObject("Planter");
                        planter.transform.SetParent(group, false);
                        planter.transform.localPosition = new Vector3(pot, 0.36f, 13.6f);
                        planter.AddComponent<BoxCollider>().size = new Vector3(1, 0.72f, 1);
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

            BatchScenery();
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

        private void Disc(Transform parent, float x, float y, float z, float radius, int rgb)
        {
            Round(parent, x, y, z, radius, 0.13f, 1, rgb).localRotation = Quaternion.Euler(
                90,
                0,
                0
            );
        }

        // Flat-shaded tapered prisms share a unit mesh per radius ratio.
        private Transform Round(
            Transform parent,
            float x,
            float y,
            float z,
            float radius,
            float height,
            float top,
            int color
        )
        {
            if (!profiles.TryGetValue(top, out Mesh mesh))
            {
                var vertices = new List<Vector3>();
                var triangles = new List<int>();
                void Triangle(Vector3 a, Vector3 b, Vector3 c)
                {
                    int n = vertices.Count;
                    vertices.Add(a);
                    vertices.Add(b);
                    vertices.Add(c);
                    triangles.Add(n);
                    triangles.Add(n + 1);
                    triangles.Add(n + 2);
                }
                const int sides = 12;
                for (int i = 0; i < sides; i++)
                {
                    float a = i * 2 * Mathf.PI / sides;
                    float b = (i + 1) * 2 * Mathf.PI / sides;
                    Vector3 u = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a));
                    Vector3 v = new Vector3(Mathf.Cos(b), 0, Mathf.Sin(b));
                    Vector3 half = Vector3.up * 0.5f;
                    Vector3 lo = u - half,
                        next = v - half;
                    Vector3 hi = u * top + half,
                        last = v * top + half;
                    Triangle(lo, hi, last);
                    Triangle(lo, last, next);
                    Triangle(half, last, hi);
                    Triangle(-half, lo, next);
                }
                mesh = new Mesh { name = "Faceted plaza profile" };
                mesh.SetVertices(vertices);
                mesh.SetTriangles(triangles, 0);
                mesh.RecalculateNormals();
                profiles.Add(top, mesh);
            }
            var obj = new GameObject("Plaza detail");
            obj.transform.SetParent(parent, false);
            obj.transform.localPosition = new Vector3(x, y, z);
            obj.transform.localScale = new Vector3(radius, height, radius);
            obj.AddComponent<MeshFilter>().sharedMesh = mesh;
            obj.AddComponent<MeshRenderer>().sharedMaterial = Paint(color);
            return obj.transform;
        }

        // Combine only the static visuals. Keep authored collider shapes and moving pickups separate.
        private void BatchScenery()
        {
            var byPaint = new Dictionary<Material, List<CombineInstance>>();
            foreach (var filter in root.GetComponentsInChildren<MeshFilter>())
            {
                var source = filter.sharedMesh;
                var renderer = filter.GetComponent<MeshRenderer>();
                if (!source || !source.isReadable || !renderer)
                    continue;
                Material paint = renderer.sharedMaterial;
                if (!byPaint.TryGetValue(paint, out var parts))
                    byPaint.Add(paint, parts = new List<CombineInstance>());
                parts.Add(
                    new CombineInstance
                    {
                        mesh = source,
                        transform = root.worldToLocalMatrix * filter.transform.localToWorldMatrix,
                    }
                );
                renderer.enabled = false;
            }
            foreach (var batch in byPaint)
            {
                var mesh = new Mesh
                {
                    name = "Plaza static geometry",
                    indexFormat = IndexFormat.UInt32,
                };
                mesh.CombineMeshes(batch.Value.ToArray(), true, true);
                scenery.Add(mesh);
                var obj = new GameObject("Plaza batch");
                obj.transform.SetParent(root, false);
                obj.AddComponent<MeshFilter>().sharedMesh = mesh;
                obj.AddComponent<MeshRenderer>().sharedMaterial = batch.Key;
            }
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
            foreach (var mesh in scenery)
                Object.Destroy(mesh);
            foreach (var mesh in profiles.Values)
                Object.Destroy(mesh);
            foreach (var paint in paints.Values)
                Object.Destroy(paint);
        }
    }
}
