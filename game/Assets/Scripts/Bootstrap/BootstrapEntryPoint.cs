using NachosRumble.Presentation;
using NachosRumble.Simulation;
using UnityEngine;
using UnityEngine.InputSystem;
using Stopwatch = System.Diagnostics.Stopwatch;

namespace NachosRumble.Bootstrap
{
    public sealed class BootstrapEntryPoint : MonoBehaviour, ISimulationStep
    {
        [SerializeField]
        private Camera lens;

        [SerializeField]
        private InputActionAsset controls;

        [SerializeField]
        private GameObject avatar;

        [SerializeField]
        private MovementProfile movement = new MovementProfile();

        [SerializeField]
        private ViewProfile cameraProfile = new ViewProfile();

        private Plaza plaza;
        private PlazaHud hud;
        private PlazaRun run;
        private RunnerBody body;
        private RunnerView view;
        private RunnerPose pose;
        private PlayerMovement motor;
        private SimulationClock clock;
        private Transform player,
            model;
        private Vector3 previous,
            current;
        private float displayHeight;
        private long pausedAt;
        private long pausedTicks;
        private bool captured;
        private InputActionMap actions;
        private InputAction move,
            look,
            jump,
            crouch,
            sprint,
            swap,
            flip,
            restart,
            release,
            capture;

        public void Configure(Camera sceneCamera, InputActionAsset inputs, GameObject fighter)
        {
            lens = sceneCamera;
            controls = inputs;
            avatar = fighter;
        }

        private void Start()
        {
            if (!lens || !controls || !avatar)
            {
                Debug.LogWarning("Generate the Bootstrap scene to start Plaza Sprint.");
                enabled = false;
                return;
            }
            actions = controls.FindActionMap("Run", true);
            move = actions.FindAction("Move", true);
            look = actions.FindAction("Look", true);
            jump = actions.FindAction("Jump", true);
            sprint = actions.FindAction("Sprint", true);
            crouch = actions.FindAction("Crouch", true);
            swap = actions.FindAction("View", true);
            flip = actions.FindAction("Shoulder", true);
            restart = actions.FindAction("Restart", true);
            release = actions.FindAction("Release", true);
            capture = actions.FindAction("Capture", true);
            actions.Enable();
            plaza = new Plaza(transform, lens);
            run = new PlazaRun(plaza.Count);
            hud = new PlazaHud(gameObject, plaza.Count);
            player = new GameObject("Player capsule").transform;
            player.SetParent(transform, false);
            model = plaza.MakeRunner(avatar);
            pose = new RunnerPose(model);
            body = new RunnerBody(player.gameObject, movement);
            view = new RunnerView(lens, model, cameraProfile);
            motor = new PlayerMovement(movement, body);
            ResetCourse();
            Capture(false);
            RenderFrame();
        }

        private void ResetCourse()
        {
            body.Teleport(Plaza.Spawn);
            previous = current = Plaza.Spawn;
            displayHeight = movement.Height;
            view.Reset();
            run.Restart();
            motor.Reset();
            pausedTicks = 0;
            clock = new SimulationClock(this, Stopwatch.Frequency, Stopwatch.GetTimestamp());
        }

        private void Capture(bool value)
        {
            long now = Stopwatch.GetTimestamp();
            if (value && !captured)
                pausedTicks += now - pausedAt;
            if (!value && (captured || pausedAt == 0))
                pausedAt = now;
            captured = value;
            Cursor.lockState = value ? CursorLockMode.Locked : CursorLockMode.None;
            Cursor.visible = !value;
        }

        private void OnApplicationFocus(bool focused)
        {
            if (!focused && captured)
                Capture(false);
        }

        private void Update()
        {
            if (release.WasPressedThisFrame())
                Capture(false);
            if (!captured)
            {
                if (capture.WasPressedThisFrame())
                    Capture(true);
                RenderFrame();
                return;
            }
            if (restart.WasPressedThisFrame())
                ResetCourse();
            view.Look(
                look.ReadValue<Vector2>(),
                swap.WasPressedThisFrame(),
                flip.WasPressedThisFrame()
            );
            Vector2 axes = move.ReadValue<Vector2>();
            Vector3 direction = view.Facing * new Vector3(axes.x, 0, axes.y);
            motor.Input.X = direction.x;
            motor.Input.Z = direction.z;
            motor.Input.Crouch = crouch.IsPressed();
            motor.Input.Sprint = sprint.IsPressed();
            motor.Input.JumpPressed |= jump.WasPressedThisFrame();
            if (!run.Finished)
                clock.AdvanceTo(Stopwatch.GetTimestamp() - pausedTicks);
            if (current.y < -5)
                ResetCourse();
            RenderFrame();
        }

        public void Simulate(long tick)
        {
            if (run.Finished)
                return;
            previous = current;
            bool active = motor.Input.X != 0 || motor.Input.Z != 0 || motor.Input.JumpPressed;
            motor.Simulate(tick);
            current = player.position;
            Vector3 delta = current + Vector3.up * 0.85f - plaza.Target(run.Next);
            run.Step(tick, active, delta.sqrMagnitude <= 1.2f ? run.Next : -1);
        }

        private void RenderFrame()
        {
            displayHeight = motor.Crouched
                ? movement.LowHeight
                : Mathf.MoveTowards(displayHeight, movement.Height, 7 * Time.unscaledDeltaTime);
            Vector3 feet = Vector3.Lerp(previous, current, clock.Interpolation);
            model.localScale = new Vector3(1, displayHeight / movement.Height, 1);
            plaza.Animate(run.Next, Time.time);
            view.Present(
                feet,
                displayHeight,
                Time.unscaledDeltaTime,
                run.Finished ? (Vector3?)null : plaza.ChipCenter
            );
            hud.Show(
                run,
                view.ThirdPerson,
                captured,
                lens,
                run.Finished ? feet : plaza.Target(run.Next)
            );
        }

        private void LateUpdate()
        {
            if (pose != null)
                pose.Animate(Time.unscaledDeltaTime, motor.Grounded, motor.Crouched);
        }

        private void OnDestroy()
        {
            if (captured)
                Capture(false);
            actions?.Disable();
            hud?.Dispose();
            plaza?.Dispose();
        }
    }
}
