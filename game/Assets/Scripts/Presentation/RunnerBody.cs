using NachosRumble.Simulation;
using UnityEngine;

namespace NachosRumble.Presentation
{
    public sealed class RunnerBody : IPlayerBody
    {
        private readonly CharacterController controller;
        private readonly MovementProfile profile;
        public const int World = 1 << 0;

        public RunnerBody(GameObject host, MovementProfile profile)
        {
            this.profile = profile;
            host.layer = 2; // Ignore Raycast. World-only queries exclude our own capsule.
            controller = host.AddComponent<CharacterController>();
            controller.radius = profile.Radius;
            controller.skinWidth = 0.035f;
            controller.minMoveDistance = 0;
            controller.stepOffset = profile.StepHeight;
            controller.slopeLimit = profile.SlopeLimit;
            Size(profile.Height);
        }

        public bool CanStand
        {
            get
            {
                Vector3 feet = controller.transform.position;
                return !Physics.CheckCapsule(
                    feet + Vector3.up * (profile.LowHeight - profile.Radius),
                    feet + Vector3.up * (profile.Height - profile.Radius),
                    profile.Radius,
                    World,
                    QueryTriggerInteraction.Ignore
                );
            }
        }

        private void Size(float height)
        {
            controller.height = height;
            controller.center = Vector3.up * (height * 0.5f);
        }

        public void Teleport(Vector3 position)
        {
            controller.enabled = false;
            Size(profile.Height);
            controller.transform.position = position;
            controller.enabled = true;
        }

        public Contact Sweep(float x, float y, float z, bool crouched)
        {
            float height = crouched ? profile.LowHeight : profile.Height;
            if (!Mathf.Approximately(controller.height, height))
                Size(height);
            CollisionFlags flags = controller.Move(new Vector3(x, y, z));
            Contact result = Contact.None;
            if ((flags & CollisionFlags.Above) != 0)
                result |= Contact.Ceiling;
            if ((flags & CollisionFlags.Below) != 0)
                result |= Contact.Ground;
            return result;
        }
    }
}
