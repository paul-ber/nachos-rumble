using UnityEngine;

namespace NachosRumble.Presentation
{
    [System.Serializable]
    public sealed class ViewProfile
    {
        public float Sensitivity = 0.105f;
        public float Distance = 3.3f;
        public float Shoulder = 0.64f;
        public float Recover = 10f;
        public float Fov = 78f;
    }

    public sealed class RunnerView
    {
        private readonly Camera lens;
        private readonly Transform model;
        private readonly ViewProfile profile;
        private float yaw,
            pitch,
            reach,
            side = 1f;
        public bool ThirdPerson { get; private set; }
        public Quaternion Facing => Quaternion.Euler(0, yaw, 0);

        public RunnerView(Camera lens, Transform model, ViewProfile profile)
        {
            this.lens = lens;
            this.model = model;
            this.profile = profile;
            lens.nearClipPlane = 0.05f;
            lens.fieldOfView = profile.Fov;
            ThirdPerson = true;
            Reset();
        }

        public void Reset()
        {
            yaw = 0;
            pitch = 7;
            reach = 0;
        }

        public void Look(Vector2 delta, bool toggle, bool swap)
        {
            yaw = Mathf.Repeat(yaw + delta.x * profile.Sensitivity, 360);
            pitch = Mathf.Clamp(pitch - delta.y * profile.Sensitivity, -80, 80);
            if (toggle)
                ThirdPerson = !ThirdPerson;
            if (swap)
                side = -side;
        }

        public void Present(Vector3 feet, float height, float dt)
        {
            Vector3 eye = feet + Vector3.up * (height - 0.19f);
            Quaternion rotation = Quaternion.Euler(pitch, yaw, 0);
            Vector3 arm = rotation * new Vector3(side * profile.Shoulder, 0.28f, -profile.Distance);
            float allowed = ThirdPerson ? arm.magnitude : 0;
            Vector3 direction = arm.normalized;
            float halfHeight =
                lens.nearClipPlane * Mathf.Tan(lens.fieldOfView * Mathf.Deg2Rad * 0.5f);
            float radius = Mathf.Max(
                0.14f,
                halfHeight * Mathf.Sqrt(1f + lens.aspect * lens.aspect) + 0.04f
            );
            if (
                allowed > 0
                && Physics.SphereCast(
                    eye,
                    radius,
                    direction,
                    out var hit,
                    allowed,
                    RunnerBody.World,
                    QueryTriggerInteraction.Ignore
                )
            )
                allowed = Mathf.Max(0, hit.distance - 0.03f);
            reach = Mathf.Min(allowed, reach + dt * profile.Recover);
            bool visible = ThirdPerson && reach > 1.05f;
            if (model.gameObject.activeSelf != visible)
                model.gameObject.SetActive(visible);
            model.SetPositionAndRotation(feet, Facing);
            lens.transform.SetPositionAndRotation(eye + direction * reach, rotation);
        }
    }
}
