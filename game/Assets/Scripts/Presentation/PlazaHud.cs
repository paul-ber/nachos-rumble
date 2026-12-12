using NachosRumble.Core;
using NachosRumble.Simulation;
using UnityEngine;
using UnityEngine.UIElements;

namespace NachosRumble.Presentation
{
    public sealed class PlazaHud
    {
        private const int Rate = BootstrapMetadata.SimulationTickRateHz;
        private static readonly string[] Times = BuildTimes();
        private static readonly string[] Distances = BuildDistances();

        private static string[] BuildTimes()
        {
            var times = new string[Rate * 120];
            for (int i = 0; i < times.Length; i++)
                times[i] = ((double)i / Rate).ToString("0.00");
            return times;
        }

        private static string[] BuildDistances()
        {
            var labels = new string[64 * 3];
            for (int i = 0; i < 64; i++)
            {
                labels[3 * i] = "<  " + i + " m";
                labels[3 * i + 1] = i + " m";
                labels[3 * i + 2] = i + " m  >";
            }
            return labels;
        }

        private readonly PanelSettings panel;

        private readonly Label timer,
            status,
            hint,
            target,
            prompt,
            record;
        private readonly VisualElement[] pips;
        private readonly Font font;
        private readonly Color dark = new Color32(36, 24, 50, 244);
        private readonly Color yellow = new Color32(255, 217, 70, 255);
        private readonly VisualElement root;
        private long lastTime = -1,
            lastBest = -1;
        private int lastNext = -1,
            lastDistance = -1;
        private bool lastView,
            lastCaptured;
        private static readonly string[] Tips =
        {
            "GO   /   Run to the golden chip",
            "UP   /   Take the steps",
            "OVER   /   Drop off the stage",
            "LOW   /   Hold C under the teal arch",
            "JUMP   /   Space over the pink rail",
            "HOME   /   One more chip",
        };

        public PlazaHud(GameObject host, int count)
        {
            panel = ScriptableObject.CreateInstance<PanelSettings>();
            panel.scaleMode = PanelScaleMode.ScaleWithScreenSize;
            panel.referenceResolution = new Vector2Int(1440, 900);
            panel.match = 0.5f;
            var overlay = new GameObject("Sprint HUD");
            overlay.SetActive(false);
            overlay.transform.SetParent(host.transform, false);
            var document = overlay.AddComponent<UIDocument>();
            document.panelSettings = panel;
            overlay.SetActive(true);
            root = document.rootVisualElement;
            font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            Badge("PLAZA  /  SPRINT", 32, 30, 236, 44, 19, yellow, dark);
            timer = Badge("0.00", 32, 74, 236, 70, 42, dark, Color.white);
            record = Badge("", 32, 144, 236, 36, 16, dark, yellow);
            status = Badge("", -1, 30, 250, 56, 21, dark, Color.white);
            status.style.right = 32;
            pips = new VisualElement[count];
            for (int i = 0; i < count; i++)
            {
                var pip = new VisualElement();
                pip.style.position = Position.Absolute;
                pip.style.right = 32 + (count - i - 1) * 42;
                pip.style.top = 90;
                pip.style.width = 40;
                pip.style.height = 7;
                root.Add(pip);
                pips[i] = pip;
            }
            hint = Badge("", -1, 30, 448, 44, 18, dark, yellow);
            Center(hint, 448);
            target = Badge("", 0, 0, 108, 36, 17, yellow, dark);
            prompt = Badge("", -1, 0, 600, 76, 25, dark, yellow);
            Center(prompt, 600);
            prompt.style.top = Length.Percent(42);
            var help = Badge(
                "WASD  Move     SHIFT  Sprint     SPACE  Jump     C  Crouch     V  View     Q  Shoulder     R  Retry     ESC  Pause",
                -1,
                -1,
                974,
                42,
                16,
                dark,
                Color.white
            );
            Center(help, 974);
            help.style.bottom = 24;
        }

        private static void Center(VisualElement element, int width)
        {
            element.style.left = Length.Percent(50);
            element.style.marginLeft = -width / 2f;
        }

        private Label Badge(string text, int x, int y, int w, int h, int size, Color bg, Color fg)
        {
            var label = new Label(text) { pickingMode = PickingMode.Ignore };
            var style = label.style;
            style.position = Position.Absolute;
            if (x >= 0)
                style.left = x;
            if (y >= 0)
                style.top = y;
            style.width = w;
            style.height = h;
            style.fontSize = size;
            style.unityFont = font;
            style.unityFontStyleAndWeight = FontStyle.Bold;
            style.unityTextAlign = TextAnchor.MiddleCenter;
            style.backgroundColor = bg;
            style.color = fg;
            root.Add(label);
            return label;
        }

        private static string TimeText(long ticks) =>
            ticks < Times.Length ? Times[ticks] : ((double)ticks / Rate).ToString("0.00");

        public void Show(
            PlazaRun run,
            bool thirdPerson,
            bool captured,
            Camera camera,
            Vector3 destination
        )
        {
            if (lastNext != run.Next || lastView != thirdPerson || lastCaptured != captured)
            {
                lastNext = run.Next;
                lastView = thirdPerson;
                lastCaptured = captured;
                status.text =
                    $"{run.Next} / {pips.Length}   •   {(thirdPerson ? "THIRD" : "FIRST")} PERSON";
                for (int i = 0; i < pips.Length; i++)
                    pips[i].style.backgroundColor = i < run.Next ? yellow : dark;
                hint.text = run.Finished ? "FINISH   /   Plaza clear" : Tips[run.Next];
                prompt.style.display =
                    run.Finished || !captured ? DisplayStyle.Flex : DisplayStyle.None;
                prompt.text = !captured
                    ? "Click to play"
                    : (run.Record ? "NEW BEST" : "FINISH")
                        + "     "
                        + TimeText(run.Elapsed)
                        + " s     /     R to retry";
                target.style.display = run.Finished ? DisplayStyle.None : DisplayStyle.Flex;
                lastDistance = -1;
            }
            if (lastTime != run.Elapsed)
            {
                lastTime = run.Elapsed;
                timer.text = TimeText(lastTime);
            }
            if (lastBest != run.Best)
            {
                lastBest = run.Best;
                record.text = lastBest == 0 ? "BEST    —" : "BEST    " + TimeText(lastBest);
            }
            if (run.Finished || root.layout.width <= 0 || float.IsNaN(root.layout.width))
                return;
            Vector3 v = camera.WorldToViewportPoint(destination);
            int direction =
                v.z < 0 ? (v.x > 0.5f ? -1 : 1)
                : v.x < 0 ? -1
                : v.x > 1 ? 1
                : 0;
            if (v.z < 0)
                v = new Vector3(direction, 0.5f, 0);
            float x = Mathf.Clamp(v.x * root.layout.width, 75, root.layout.width - 75);
            float y = Mathf.Clamp(
                (1 - v.y) * root.layout.height - 88,
                120,
                root.layout.height - 125
            );
            target.style.left = x - 54;
            target.style.top = y;
            int metres = Mathf.CeilToInt(Vector3.Distance(camera.transform.position, destination));
            int key = Mathf.Clamp(metres, 0, 63) * 3 + direction + 1;
            if (lastDistance == key)
                return;
            lastDistance = key;
            target.text = Distances[key];
        }

        public void Dispose() => Object.Destroy(panel);
    }
}
