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
            record,
            controls,
            shortcuts,
            title;
        private readonly VisualElement[] pips;
        private readonly Font font;
        private readonly Color dark = new Color32(36, 24, 50, 244);
        private readonly Color yellow = new Color32(255, 217, 70, 255);
        private readonly VisualElement root;
        private float markerTop;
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
            root.style.position = Position.Absolute;
            root.style.left = root.style.right = root.style.top = root.style.bottom = 0;
            font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            title = Badge("title", "PLAZA SPRINT", yellow, dark);
            timer = Badge("timer", "0.00", dark, Color.white);
            record = Badge("best", "", dark, yellow);
            status = Badge("count", "", dark, Color.white);
            pips = new VisualElement[count];
            for (int i = 0; i < count; i++)
            {
                var pip = new VisualElement { pickingMode = PickingMode.Ignore };
                pip.style.position = Position.Absolute;
                root.Add(pip);
                pips[i] = pip;
            }

            hint = Badge("cue", "", dark, yellow);
            target = Badge("marker", "", yellow, dark);
            prompt = Badge("prompt", "", dark, yellow);
            controls = Badge(
                "movement-keys",
                "WASD   Move      SHIFT   Sprint      SPACE   Jump      C   Crouch",
                dark,
                Color.white
            );
            shortcuts = Badge(
                "view-keys",
                "V   View       Q   Shoulder       R   Retry       ESC   Pause",
                dark,
                yellow
            );
            root.RegisterCallback<GeometryChangedEvent>(OnResize);
            Layout(1440, 900);
        }

        private void OnResize(GeometryChangedEvent change)
        {
            Layout(change.newRect.width, change.newRect.height);
        }

        // Reserve disjoint bands for the stats, world marker and controls.
        private void Layout(float width, float height)
        {
            if (!(width > 0 && height > 0))
                return;
            float k = Mathf.Min(1.18f, width / 960f, height / 590f);
            float w = width / k;
            float h = height / k;
            float middle = w * 0.5f;
            void Place(VisualElement item, float x, float y, float sx, float sy, float size)
            {
                var style = item.style;
                style.left = x * k;
                style.top = y * k;
                style.width = sx * k;
                style.height = sy * k;
                style.fontSize = size * k;
            }

            Place(title, 22, 20, 188, 32, 16);
            Place(timer, 22, 52, 188, 49, 33);
            Place(record, 22, 101, 188, 28, 15);
            Place(status, w - 240, 20, 218, 42, 17);
            for (int i = 0; i < pips.Length; i++)
            {
                float pitch = 220f / pips.Length;
                Place(pips[i], w - 240 + i * pitch, 66, pitch - 2, 6, 1);
            }
            Place(hint, middle - 198, 20, 396, 42, 17);
            Place(prompt, middle - 285, h * 0.48f - 35, 570, 70, 24);
            Place(controls, middle - 332, h - 90, 664, 36, 17);
            Place(shortcuts, middle - 332, h - 54, 664, 34, 16);
            Place(target, 0, 0, 100, 34, 17);
            markerTop = 144 * k;
        }

        private Label Badge(string name, string text, Color bg, Color fg)
        {
            var label = new Label(text) { name = name, pickingMode = PickingMode.Ignore };
            var style = label.style;
            style.position = Position.Absolute;
            style.whiteSpace = WhiteSpace.NoWrap;
            style.overflow = Overflow.Hidden;
            style.unityFont = font;
            style.unityFontStyleAndWeight = FontStyle.Bold;
            style.unityTextAlign = TextAnchor.MiddleCenter;
            style.backgroundColor = bg;
            style.color = fg;
            style.paddingLeft = style.paddingRight = style.paddingTop = style.paddingBottom = 0;
            style.marginLeft = style.marginRight = style.marginTop = style.marginBottom = 0;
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
                target.style.display =
                    run.Finished || !captured ? DisplayStyle.None : DisplayStyle.Flex;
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
            if (run.Finished || !captured || !(markerTop > 0) || !(root.layout.width > 0))
                return;
            Vector3 v = camera.WorldToViewportPoint(destination);
            int direction =
                v.z < 0 ? (v.x > 0.5f ? -1 : 1)
                : v.x < 0 ? -1
                : v.x > 1 ? 1
                : 0;
            if (v.z < 0)
                v = new Vector3(direction, 0.5f, 0);
            float k = markerTop / 144f;
            float x = Mathf.Clamp(v.x * root.layout.width, 68 * k, root.layout.width - 68 * k);
            float y = Mathf.Clamp(
                (1 - v.y) * root.layout.height - 82 * k,
                markerTop,
                root.layout.height - 140 * k
            );
            target.style.left = x - 50 * k;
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
