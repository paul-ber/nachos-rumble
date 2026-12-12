using UnityEngine;

namespace NachosRumble.Presentation
{
    [System.Serializable]
    public sealed class ViewProfile
    {
        public float Sensitivity = 0.105f;
        public float Distance = 3.85f;
        public float Shoulder = 1.25f;
        public float Lift = 0.72f;
        public float Recover = 10f;
        public float Fov = 78f;
    }

    public sealed class RunnerView
    {
        private readonly Camera lens;
        private readonly Transform model;
        private readonly ViewProfile profile;
        private readonly Renderer[] avatarRenderers;
        private bool hiddenByTarget;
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
            avatarRenderers = model.GetComponentsInChildren<Renderer>(true);
            lens.nearClipPlane = 0.05f;
            lens.fieldOfView = profile.Fov;
            ThirdPerson = true;
            Reset();
        }

        public void Reset()
        {
            yaw = 0;
            pitch = 12;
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

        public void Present(Vector3 feet, float height, float dt, Vector3? chip = null)
        {
            Vector3 eye = feet + Vector3.up * (height - 0.19f);
            Quaternion rotation = Quaternion.Euler(pitch, yaw, 0);
            Vector3 arm =
                rotation * new Vector3(side * profile.Shoulder, profile.Lift, -profile.Distance);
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
            Vector3 position = eye + direction * reach;
            lens.transform.SetPositionAndRotation(position, rotation);
            // Hide only the local avatar when it crosses the line to the pickup.
            // World geometry continues to occlude it. Hysteresis avoids flicker at the brim.
            if (visible && chip.HasValue)
            {
                Vector3 toChip = chip.Value - position;
                float distance = toChip.magnitude;
                var ray = new Ray(position, toChip.normalized);
                bool covered = false;
                foreach (Renderer part in avatarRenderers)
                {
                    Bounds bounds = part.bounds;
                    bounds.Expand(hiddenByTarget ? 0.32f : 0.12f);
                    if (bounds.IntersectRay(ray, out float hitDistance) && hitDistance < distance)
                    {
                        covered = true;
                        break;
                    }
                }
                SetOcclusion(covered);
            }
            else
                SetOcclusion(false);
        }

        private void SetOcclusion(bool covered)
        {
            if (hiddenByTarget == covered)
                return;
            hiddenByTarget = covered;
            foreach (Renderer part in avatarRenderers)
                part.shadowCastingMode = covered
                    ? UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly
                    : UnityEngine.Rendering.ShadowCastingMode.On;
        }
    }
}
