using UnityEngine;

namespace NachosRumble.Presentation
{
    // Drive the original rig by measured joint directions, independent of its local FBX axes.
    public sealed class RunnerPose
    {
        private sealed class Bone
        {
            private readonly Transform root;
            private readonly Transform end;
            private readonly Quaternion rest;

            public Bone(Transform[] joints, string from, string to)
            {
                foreach (Transform joint in joints)
                {
                    if (joint.name.EndsWith(from, System.StringComparison.Ordinal))
                        root = joint;
                    if (joint.name.EndsWith(to, System.StringComparison.Ordinal))
                        end = joint;
                }
                if (root)
                    rest = root.localRotation;
            }

            public void Point(Vector3 direction)
            {
                if (!root || !end)
                    return;
                root.localRotation = rest;
                Vector3 axis = end.position - root.position;
                if (axis.sqrMagnitude > 0.000001f)
                    root.rotation = Quaternion.FromToRotation(axis, direction) * root.rotation;
            }
        }

        private sealed class Side
        {
            private readonly Bone thigh,
                shin,
                arm,
                forearm;

            public Side(Transform[] joints, string suffix)
            {
                thigh = new Bone(joints, "Hip" + suffix, "Knee" + suffix);
                shin = new Bone(joints, "Knee" + suffix, "Ankle" + suffix);
                arm = new Bone(joints, "Shoulder" + suffix, "Elbow" + suffix);
                forearm = new Bone(joints, "Elbow" + suffix, "Wrist" + suffix);
            }

            public void Set(Vector3 stride, Vector3 forward, Vector3 outward, float bend)
            {
                thigh.Point(Vector3.down + stride + forward * bend);
                shin.Point(Vector3.down + stride * 0.55f - forward * bend);
                arm.Point(Vector3.down + outward * 0.22f - stride * 0.8f);
                forearm.Point(Vector3.down * 0.45f + forward - stride * 0.45f);
            }
        }

        private readonly Transform model;
        private readonly Side left,
            right;
        private Vector3 previous;
        private float phase;

        public RunnerPose(Transform model)
        {
            this.model = model;
            Transform[] joints = model.GetComponentsInChildren<Transform>(true);
            left = new Side(joints, "_L");
            right = new Side(joints, "_R");
            previous = model.position;
        }

        public void Animate(float dt, bool grounded, bool crouched)
        {
            Vector3 delta = model.position - previous;
            previous = model.position;
            delta.y = 0;
            if (!model.gameObject.activeSelf)
                return;
            float distance = delta.magnitude;
            float weight = Mathf.Clamp01(distance / Mathf.Max(0.001f, dt * 6));
            phase = Mathf.Repeat(phase + distance * 2.1f, 2 * Mathf.PI);
            Vector3 stride = grounded
                ? delta.normalized * (0.65f * weight * Mathf.Sin(phase))
                : model.forward * 0.36f;
            float bend =
                crouched ? 0.55f
                : grounded ? 0.07f + weight * 0.12f
                : 0.42f;
            left.Set(stride, model.forward, -model.right, bend);
            right.Set(-stride, model.forward, model.right, bend);
        }
    }
}
