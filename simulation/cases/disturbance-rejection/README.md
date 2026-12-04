# disturbance-rejection

**Disturbance Rejection** (until 2026-11-27: Cutting Force Rejection, in `cutting-force-rejection/`).
A web page that shows how well a digital position controller holds a stage still while a milling
cutter pushes on it, and how well it follows a circle and a straight line. It compares three
drives, each with a checkbox:

- **Linear motor.** The stage mass only.
- **Ball-screw servo, collocated.** A BLDC motor drives a ball screw through a coupling. The
  controller reads the rotary encoder on the motor.
- **Ball-screw servo, non-collocated.** The same drive. The controller reads a linear encoder on the
  stage.

Two controllers can be chosen:

- **Single-loop controller.** One loop from the position error straight to the motor force, plus
  acceleration feedforward m_tot·a.
- **Cascade controller.** A position PID around a velocity PI, with the velocity derived from the
  encoder position, a low-pass output filter, and the feedforward Vff, Aff and Vcff. The structure
  follows the Copley Controls drive manuals (sources below).

Both controllers can drive the motor through a **current loop**: a PI controller at 16 kHz, as in
the Copley Xenus Plus, with the MAXWELL MK21 coil as default (see "Current loop" below). The current
loop is tuned automatically, with the same robustness rules.

For each case the page tunes the controller with the same robustness rules (see below), and shows
the open loop, the sensitivity, the compliance, the stiffness, the vibration of the stage, the
force and power the controller must deliver, the depth of cut where chatter starts, the contour
error on a circle and the following error on a straight line. Every measured position is rounded to
the encoder resolution in the time simulations.

**Open it:** <https://refaqt.github.io/aqtuator/disturbance-rejection/>. The old address
<https://refaqt.github.io/aqtuator/cutting-force/> forwards to it. No server and no install. It runs
in the browser, online or opened straight from disk.

**Tool:** plain HTML and JavaScript. The checks need Node 18 or newer, no packages.

```bash
node simulation/cases/disturbance-rejection/check_model.mjs
```

To run the page from a local clone, open `index.html` in the browser. No server is needed. The
model file `control_model.js` is a plain script, not a module, because browsers refuse to load a
module for a page opened straight from disk.

Logs: [2026-09-28](../../../docs/log/2026-09-28_cutting-force-rejection.md),
[ball screw, 2026-09-28](../../../docs/log/2026-09-28_ball-screw-servo-cases.md),
[robust tuning, 2026-09-28](../../../docs/log/2026-09-28_robust-tuning-and-damping.md),
[chatter, 2026-09-29](../../../docs/log/2026-09-29_chatter-limit.md).

## Inputs

| Input | Default | Note |
| --- | --- | --- |
| Force amplitude | 50 N | Peak of the sine part |
| Force mean | 50 N | |
| Number of teeth | 2 | |
| Spindle speed | 12000 rev/min | Tooth frequency = teeth · rev/min / 60 = 400 Hz |
| Stage mass | 20 kg | The moving stage, in all three cases. The model file default is 2 kg |
| Loop rate | 4000 Hz | The loop rate of the velocity and position loops of the Copley Xenus Plus. The model file default is 10000 Hz, so the checks see 10 kHz |
| Sensitivity peak limit | 6 dB | The usual limit for motion systems, see the tuning rules |
| Resonance spread | ±15 % | The margins must hold with each resonance this much off |
| Ball-screw pitch | 5 mm | Per revolution |
| Coupling stiffness | 450 N·m/rad | Between motor and screw |
| Ball-screw diameter | 16 mm | Steel, 7850 kg/m³, a solid cylinder for the inertia |
| Ball-screw length | 400 mm | |
| BLDC rotor inertia | 119 g·cm² | |
| Coupling damping ratio | 0.02 | Metal bellows or disc coupling. An estimate, range 0.01 to 0.03, see below |
| Screw root diameter | 13.324 mm | HIWIN 16-5 (see sources below) |
| Nut distance from the fixed bearing | 380 mm | The far end of the screw, the worst case |
| Nut stiffness | 118 N/µm | HIWIN 16-5T4 |
| Fixed bearing stiffness | 104 N/µm | TBI Motion BK12 |
| Axial damping ratio | 0.02 | Of the stage on the axial spring. An estimate, range 0.01 to 0.05, see below |
| Controller | cascade | Or the single loop. The model file default is the single loop |
| Exact feedforward | on | Cascade only. Off: the standard values Aff = m/Vp, Vcff = 0 |
| Encoder resolution | 0.1 µm | Per count, in linear terms at the stage, for every encoder. 0: no rounding. The model file default is 0, so the checks and the hard turning page see no rounding |
| Circle diameter | 50 mm | Two equal stages, X and Y |
| Feed on the circle | 3000 mm/min | |
| Speed on a straight line | 1 mm/min | At 0.1 µm and 4000 Hz, one count every 24 samples |
| Current loop | on | Off: the controller output is the force itself, as before. The model file default is off, so the checks and the hard turning page see no current loop unless they ask for it |
| Current loop rate | 16000 Hz | Copley Xenus Plus. Rounded to a whole multiple of the loop rate |
| Computation delay | one current sample | On by default, with a switch. Not confirmed for Copley |
| Current measurement range | ±9 A | Full span 18 A. A larger current reads as ±9 A |
| Current measurement resolution | 12 bits | Over the full span: one step is 18 A / 4096 = 4.39 mA. 0: no rounding. The model file has the same defaults; they only act with the current loop on |
| DC bus voltage | 325 V | 230 VAC mains |
| Linear motor: force constant, R at 25 °C, R hot, L | 92.5 N/A rms, 13.8 Ω, 19.0 Ω, 64.0 mH | MAXWELL MK21, line to line, R hot at 120 °C |
| BLDC: torque constant, R at 25 °C, R hot, L | 0.0736 N·m/A rms, 13.8 Ω, 19.0 Ω, 64.0 mH | **Placeholder**: the MK21 coil, with Kt = 92.5 N/A · 5 mm/2π. There is no data sheet for the BLDC yet |

The defaults are an SFU1605 screw with a BK12 fixed support at the motor end and a supported far
end. The page has no computation delay: the controller applies the new
force in the same sample. The hold lag of half a sample is in the plant.

## What the model does

- **Linear motor plant.** G(s) = 1/(m·s²). The controller force is held for one sample (zero-order
  hold), so the discrete plant is G(z) = T²(z + 1) / (2m(z − 1)²). This already holds the half-sample
  lag of the hold.
- **Ball-screw plant.** Written in linear terms with r = pitch/2π. The motor torque τ becomes the
  force u = τ/r. So all cases share the units N, µm/N and N/µm.
  - Three masses in a chain: the rotor m₁ = J_rotor/r² (18.8 kg), the screw m_s = J_screw/r²
    (31.9 kg, J_screw = π·ρ·L·d⁴/32), and the stage m (2 kg).
  - The coupling joins rotor and screw: k_c = coupling stiffness/r² (711 N/µm).
  - The axial spring joins screw and stage. It is three springs in series,
    1/k_a = 1/k_shaft + 1/k_nut + 1/k_bearing. With the fixed bearing at the motor end, the shaft
    between the bearing and the nut carries the load: k_shaft = E·π·d_root²/4 / x_nut, with
    E = 206 GPa. At the defaults: shaft 76, nut 118, bearing 104, together 32 N/µm.
  - Each spring has a damper c = 2ζ·√(k·μ), with μ the masses on either side of it. Each ζ is
    exact for its own mode when the other spring is rigid.
  - The motor force acts on m₁, the cutting force on the stage. The page always shows the stage
    position. The controller reads the motor (collocated) or the stage (non-collocated).
  - Two resonances: 646 Hz (mostly the stage bouncing on the axial spring) and 1.24 kHz (mostly the
    motor against the screw on the coupling). The motor encoder also sees two antiresonances, at
    600 Hz and 796 Hz.
  - The plant with its hold comes from one matrix exponential, so it is exact at the samples. For
    one mass it equals the formula above (a check tests this).
- **Single-loop controller.** C(s) = K · 1/s · (s + 2πf_i)(s + 2πf_d) / (s + 2πf_lp)², with f_i = f_b/10,
  f_d = f_b/3, f_lp = 4·f_b. The three factors are translated to discrete time with the bilinear rule
  (Tustin) and run as difference equations.
- **Tuning, the same rules for each case.** K makes |C·G| = 1 at f_b. f_b is the highest bandwidth,
  counted up from a slow one, where the loop meets all of these rules:
  1. **Sensitivity peak at most 6 dB.** The sensitivity S = 1/(1 + C·G) says how much the loop
     amplifies a disturbance. Its peak Ms is 1 over the closest distance between C·G and the point
     −1. Ms ≤ 2 (6 dB) keeps that distance at least 0.5 in any direction. This one rule already
     gives at least 6 dB gain margin and 29° phase margin. It is the rule that catches a loop gain
     near 1 where the phase is near −180°.
  2. **Phase margin at least 30°** wherever |C·G| crosses 1, also near a resonance.
  3. **Gain margin at least 6 dB** wherever the phase crosses −180° with |C·G| below 1.
  4. **A stable closed loop** at the samples (its largest pole has |z| < 1).
  5. **Rules 1 to 4 hold with the resonances off by ±15 %.** The controller is designed on the
     nominal plant and then tested on 9 plants: the coupling stiffness and the axial stiffness each
     at (1 − 0.15)², 1 and (1 + 0.15)². A real resonance is never exactly where a model puts it. The
     linear motor has no resonance, so its family is one plant, with the same limits.

  The search stops at the first bandwidth where a rule breaks. A loop that would meet the rules
  again at a higher bandwidth, with a resonance above 0 dB, is not used. A dense set of test
  frequencies around each resonance makes sure a narrow peak is not missed. The stability test
  also catches a peak so sharp that no grid sees it. Sources for the limits: Åström and Murray,
  *Feedback Systems*, chapter "Robust performance" (Ms of 1.2 to 2 is the usual range); Bruijnen,
  van de Molengraft and Steinbuch,
  [Optimization aided loop shaping for motion systems](https://pure.tue.nl/ws/files/1735760/722626141095799.pdf)
  (a sensitivity peak below 6 dB).
- **Single-loop feedforward.** The force m_tot·a is added to the controller output, with a the
  acceleration of the path and m_tot the mass line seen at the motor: m for the linear motor,
  m₁ + m_s + m for the ball screw.
- **Cascade controller.** The controller is written as a row of two transfer functions,
  u = −c_y·y_m − c_x·x_motor (plus the feedforward, which is outside the loop). Per sample:
  - position PID: e_p = r − y_m, v_cmd = Kg·(Pp·e_p + Pi·Σ T·e_p + Pd·Δe_p/T) + Vff·v + Aff·a, Kg = 1;
  - derived velocity: v_m = (x_m[k] − x_m[k−1])/T, always from the motor encoder (for the linear
    motor, from the stage encoder);
  - velocity PI: e_v = v_cmd − v_m, u_v = Vp·e_v + Vi·Σ T·e_v + Vcff·v_cmd;
  - output filter: a two-pole Butterworth low pass (RBJ biquad) gives the motor force u. There is no
    current loop.

  So c_y = F·(Cv + Vcff)·Kg·Cp and c_x = F·Cv·D, with D = (1 − z⁻¹)/T. The loop is cut open at the
  motor force: L = c_y·G_mu + c_x·G_xu, and the robustness rules apply to this L. The same code
  (`ctrlStep`) runs in the time simulation and in the stability test.
- **Cascade tuning.** One bandwidth is searched, f_v. Vp makes the velocity loop gain 1 at f_v,
  Vi = Vp·2π·f_v/6, the output filter sits at 8·f_v (at most 0.4·f_s), f_p = f_v/3, Pp = 2π·f_p,
  Pi = Pp·2π·f_p/10, Pd = 0.1. The ratios are in `CASCADE` in the model file; they gave the
  stiffest loops at the defaults in a scan of nP 2 to 6, nI 4 to 10, nO 2 to 8. The rules must hold
  twice, on the same plant family: for the velocity loop alone (the position loop off), and for the
  whole loop. Tuning the velocity loop to its own limit first, then the position loop, does not
  work: the whole loop then already breaks the 6 dB limit at the lowest f_p.
- **Cascade feedforward.** Vff and Aff add to the speed command, not to the force. So they reach the
  force through the velocity PI. When the stage follows the path exactly, the speed error is A·a,
  with A = Aff + T/2 (the derived velocity lags half a sample behind the profile speed). The
  integrator then holds Vi·A·v, so the force is Vp·A·a + Vi·A·v + Vcff·(v + Aff·a). This is m_tot·a
  when
  - Vff = 1 (100 %), which does not depend on the velocity loop (no viscous friction in the model);
  - Vcff = −Vi·A, which cancels the speed-proportional force that the integrator builds up;
  - Vi·A² − (Vp + Vi·T/2)·A + m_tot = 0 (the smaller root).

  So Aff and Vcff change whenever Vp or Vi change. With "exact feedforward" off, the standard values
  Aff = m_tot/Vp and Vcff = 0 are used. Then the integrator adds about m_tot·(Vi/Vp)·v: about 70 N
  at 50 mm/s for the linear motor at the defaults. The position loop pushes it back. A check shows
  it with the position loop off: the exact values follow a ramp to 50 mm/s within 10 nm, the
  standard ones fall 15 µm behind. Vcff is inside the loop, so it is part of the tuning. Whether a
  real drive accepts a negative Vcff is **not confirmed**.
- **Current loop.** The controller output u is then a force command, i_cmd = u/Kf, held over the
  sample of the outer loops. The current loop runs N = f_cl/f_s times per sample (4 at the page
  defaults).
  - Coil, one equivalent phase, current i in A rms: L·di/dt = v − R·i − (Kf/3)·v_motor, force Kf·i,
    with R = R_LL/2 and L = L_LL/2. Over three phases the back EMF takes exactly the mechanical power
    Kf·i·v. For the MK21, Ke = 53.4 V/(m/s) line to line gives 3 · 53.4/√3 = 92.5 N/A, the same as
    Kf. For the ball screw, Kf = Kt/r in linear terms, and the back EMF uses the motor speed.
  - Controller, as Copley: e = i_cmd − i, v = Cp·e + Ci·Σ T_c·e. With the delay, v reaches the coil
    one current sample later. The voltage is not limited.
  - Tuning: Ci/Cp = R/L, so the PI zero sits on the coil pole. Cp makes the loop gain 1 at f_i.
    f_i is the highest bandwidth where the loop meets rules 1 to 4, with R at 25 °C and hot, on the
    coil held still. At the defaults: f_i = 1.16 kHz (−3 dB at 2.92 kHz), Cp = 230 V/A,
    Ci = 49 600 V/(A·s), with the delay. Without it: about 2.6 kHz. CME calls 1.2 kHz ± 200 Hz
    typical; the Xenus Plus guide gives "> 2 kHz".
  - Lifting: the current loop over one outer sample, with i_cmd held, is one exact linear step
    (`liftedStep`), with the mechanics and the back EMF in it. The outer loops, their tuning, the
    compliance and the chatter all use it. The plant family doubles: every plant with the coil cold
    and hot.
  - Time simulation: each current sample is simulated. The power is then Kf·i times the speed,
    summed with the trapezoid rule, so its mean is no longer exact. The table shows the peak
    current and the peak line-to-line voltage (√6 times the phase voltage) against the bus.
- **Measured error.** The circle and the line also give the error the controller measures: r − y_m
  on the line, and on the circle the radius from the two rounded positions it reads. The charts show
  it dashed. For the collocated ball screw y_m is the motor encoder, which does not see the springs.
- **Encoder resolution.** In every time simulation each measured position is rounded to a whole
  number of counts, q·round(x/q). The derived velocity can only change in steps of q·f_s (1 mm/s at
  the defaults). The frequency charts leave the rounding out.
- **Current resolution.** With the current loop, the current that the PI current loop reads is
  rounded in every time simulation: q_i·round(i/q_i), with q_i = 2·range/2^bits (18 A / 4096 =
  4.39 mA at the defaults), and clipped at ±range. The step acts on the model current (A rms, one
  equivalent phase), not on the instantaneous phase current. The tuning and the frequency charts
  leave the rounding out; it acts like noise.
- **Circle and straight line.** No cutting force. The speed ramps up over 0.1 s,
  v = V·(1 − cos(πt/t_r))/2, then stays constant. The profile gives r, v and a at each sample, like a
  trajectory generator. Circle: x = R·(cos θ − 1), y = R·sin θ, one simulation per axis, two equal
  stages. The contour error is the radius of the stage path minus R, over one full turn after the
  loop has settled. Line: the error is r − x at the stage, over at least 50 ms and 30 encoder counts.
  Both use the stage position at the samples. A very slow feed on a large circle is cut at 1.5
  million samples.
  Both error charts start zoomed in on 20 samples (5 ms at 4000 Hz), with a dot at each sample of
  the true error. A button shows the whole run and zooms back in; a slider moves the window. Every
  sample is kept, up to 400 000 samples per run.
- **Position on the circle and the line.** Three charts show the measured and the actual position:
  X and Y of the circle (mm), and the line (µm). The measured position is the rounded position the
  controller reads for its position loop: the stage encoder, or the motor encoder for the
  collocated ball screw. The actual position is the stage at the samples. The charts start zoomed
  in on 20 samples, with the same button and slider as the speed charts.
- **Speed on the circle and the line.** Three charts show the measured and the actual speed: X
  and Y of the circle, each on its own, and the line. The measured speed is (y_q[k] − y_q[k−1])/T
  from the rounded encoder position: the motor encoder for the cascade (the speed its velocity loop
  uses), the position encoder for the single loop (which does not use a speed). The actual speed is
  the true speed of the stage at the samples. With rounding, the measured speed moves in steps of
  q·f_s (24 mm/min at 0.1 µm and 4000 Hz). The charts start zoomed in on 20 samples (5 ms at
  4000 Hz). A button shows the whole run, and a slider moves the window. Every sample is kept, up
  to 400 000 samples per run.
- **Current on the circle and the line.** Three charts show the measured and the actual motor
  current, in mA rms of one equivalent phase: X and Y of the circle, and the line. With the current
  loop on, the actual current is the coil current, and the measured current is what the PI current
  loop reads (rounded to the current resolution, clipped at the range). Both are kept at every
  current sample, so N values per sample (4 at 16 kHz and 4 kHz). With the current loop off, nothing
  is measured: the charts show only the force command divided by Kf. The window is 20 samples of the
  position loop, with the same kind of button and slider as the speed charts.
- **Compliance.** The cutting force acts on the stage.
  Y/F_d = G_sd − G_su·(c_y·G_md + c_x·G_xd)/(1 + L), in µm/N, where m is the measured position, x
  the motor and s the stage. For the linear motor with the single loop this is G/(1 + G·C). The
  stiffness is its inverse, in N/µm.
- **Vibration.** A time simulation: the plant moves in continuous time and is integrated exactly
  between samples, and the controller runs once per sample. The amplitude is half the peak-to-peak
  motion of the stage after the start transient, also between samples. It still holds when the tooth
  frequency is above half the loop rate, where the discrete transfer functions stop.
- **Controller force.** The force u after the hold. The force ratio is the steady amplitude of u
  divided by F_amp, in N/N. For the ball screw the table also gives the motor torque, u·r.
- **Controller power.** u·v, the force times the speed where it pushes: the stage for the linear
  motor, the motor for the ball screw. In W at the force amplitude on the page. The mean power is
  exact: u is constant over each sample, so each sample adds u·Δx of work.
- **Chatter.** Regenerative chatter in one direction: each tooth cuts the wave the last tooth left.
  The loop is 1 + K·a·(1 − e^(−jωT))·G(jω) = 0, with a the depth of cut, K the cutting stiffness,
  T = 60/(teeth · rev/min) and G the compliance at the stage. A real depth solves it only where
  Re G < 0:
  - a_lim = −1/(2·K·Re G(jω_c)), and the speed follows from the phase: ω_c·T = ε + 2πk, with
    ε = 2·arg G − π (taken in 0 to 2π) and k = 0, 1, 2 … Each k is one stability lobe.
  - The lowest depth over all chatter frequencies is −1/(2·K·min Re G). Below it, the cut is stable at
    every spindle speed. It is the floor under the lobes, and it does not depend on the speed.
  - In milling (Altintas and Budak, zero-order method, one direction) the constant has the teeth and
    a directional factor in it, but the depth stays proportional to −1/Re G. K and these constants
    are the same for all drives. So the page shows −1/Re G divided by the floor of the collocated
    ball screw, and no cutting stiffness is needed.
  - G here is the stage position per newton of a true sine force, at the samples, with the
    controller running. It is exact (it equals the sampled steady state). The compliance chart holds
    the force over each sample, which adds half a sample of lag and moves the real part by 10 to
    25 % near its lowest point. So the chatter chart does not use that one.
  - Sources: J. Tlusty, *Manufacturing Processes and Equipment*, chapter on chatter; Y. Altintas,
    *Manufacturing Automation*, chapter on machine tool vibrations (orthogonal cutting and the
    zero-order milling method).
    The check tests the formula against the textbook result for one mass on a spring,
    min Re G = −1/(4kζ(1 + ζ)) at ω/ω_n = √(1 + 2ζ), and puts each lobe point back into the loop
    equation.

`check_model.mjs` checks, for each case, that all robustness rules hold on all 9 plants, that the
rules break 2 % above f_b, that the sensitivity peak matches a dense scan, the phase margin and
crossover, the stability, what a
constant force leaves behind, that the simulation matches compliance × force within 2 % up to 2·f_b,
that the controller force matches the transfer function within 2 %, and that the mean controller
power matches an exact steady-state solution at the samples (also above half the loop rate). It also
checks that the matrix plant equals the formula for one mass, that f_b does not depend on the mass
of the linear motor stage, that stiff springs behave as one mass m₁ + m_s + m, that a very stiff
axial spring gives back the two-mass model (f_b 159 Hz), that the two resonances sit at the natural
frequencies of the chain, that a soft axial spring, a narrow resonance and a very sharp resonance do
not break the tuning, that the stability test agrees with the gain margin, and that the Tustin
controller matches C(s) at low frequency. For chatter it checks that the fast sine compliance equals
the sampled steady state, that the lobes give the textbook result for one mass on a spring, that
each lobe point solves the loop equation, and that the lobes touch the floor but never go below it.
The per-case checks run for both controllers. For the cascade it also checks the velocity loop
alone on all plants, that the feedforward solves its equation, that with the position loop off the
exact feedforward follows a ramp and the standard one does not, that without rounding both
controllers follow the circle and the line (the collocated ball screw within its spring deflection
a_c·((m_s + m)/k_c + m/k_a)), and that with 0.1 µm rounding all errors stay within three counts.
The per-case checks also run with the current loop on (all but the mean power). For the current loop
it checks the rules on the coil cold and hot, that the loop gain is 1 at f_i and a rule breaks 2 %
above it, that the closed loop is 1 at low frequency, that the lifted plant equals a run of the
current loop sample by sample, that a very fast current loop without delay gives back the ideal
force, that the delay lowers the bandwidth, and that the energy into the coil equals the copper
loss, the magnetic energy and the mechanical work. The measured error equals the true error without
rounding, and stays within the rounding of it with rounding.

## What it shows

### With the current loop, at the page defaults (4 kHz, 20 kg, 0.1 µm)

| Case | Controller | Bandwidth, current loop off → on | Lowest stiffness, N/µm | Chatter floor, N/µm | Peak when the cut starts, µm | Peak current, A rms | Peak line-to-line voltage, V |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Linear motor | single loop | f_b 115 → 62 Hz | 3.99 → 1.17 | 12.1 → 3.57 | 11.5 → 38.0 | 0.86 | 36 |
| Linear motor | cascade | f_v 271 → 197 Hz | 21.3 → 11.0 | 96 → 52 | 2.3 → 3.7 | 1.42 | 242 |
| Ball screw, collocated | single loop | f_b 35.6 → 34.1 Hz | 1.32 → 1.21 | 3.55 → 3.45 | 34.0 → 37.1 | 0.84 | 25 |
| Ball screw, collocated | cascade | f_v 20.0 → 19.3 Hz | 0.38 → 0.36 | 2.79 → 2.58 | 88 → 94 | 0.71 | 17 |
| Ball screw, non-collocated | single loop | f_b 30.0 → 29.9 Hz | 0.95 → 0.95 | 3.64 → 3.50 | 46.0 → 46.3 | 0.83 | 27 |
| Ball screw, non-collocated | cascade | f_v 21.1 → 20.2 Hz | 0.43 → 0.39 | 3.20 → 2.88 | 77 → 85 | 0.71 | 17 |

Current loop with the one-sample delay. The ball-screw rows use the placeholder coil. The table
was made with the exact current, before the current resolution was added. The stiffness and the
chatter floor do not depend on it.

**Current resolution, ±9 A over 12 bits (4.39 mA), cascade, measured on the page:**

| Case | Vibration amplitude, µm, exact → 12 bits | Line error rms, µm, exact → 12 bits | Circle error rms, µm, exact → 12 bits |
| --- | --- | --- | --- |
| Linear motor | 0.769 → 0.788 | 0.0237 → 0.0239 | 0.0182 → 0.0185 |
| Ball screw, collocated | 0.550 → 0.554 | 0.0041 → 0.0135 | 0.0701 → 0.0761 |
| Ball screw, non-collocated | 0.550 → 0.553 | 0.0048 → 0.0164 | 0.0060 → 0.0251 |

The vibration under the cutting force hardly changes. On the slow line and the circle the ball
screw error grows three to four times, but it stays far below one encoder count (0.1 µm). At 4 bits
(1.1 A steps) the errors grow to several µm.

- **The current loop costs the linear motor about half its stiffness.** Its loops are limited by
  lag alone. The current loop adds about 0.4 outer samples of lag (3.8° at 100 Hz), on top of the
  half sample of the hold. So the single loop falls from 115 to 62 Hz, about 0.5/(0.5 + 0.42) of
  its old value. The lowest stiffness and the chatter floor fall by a factor 2 to 3.
- **The ball screw hardly changes** (3 to 10 %). Its resonances set the limit, and they are far
  below the current loop.
- **Without the delay** the current loop reaches about 2.6 kHz, and the linear single loop 92 Hz.
  Whether the Copley drive has this delay is not confirmed; a measured current loop Bode plot would
  settle it.
- **The cascade of the linear motor asks 242 V of the 325 V bus**, mostly to follow encoder noise:
  the derived velocity jumps one count per sample, and Vp turns that into force. The voltage is not
  limited in the model. A lower output filter would reduce it.
- **The measured error is larger than the true error** on the linear motor and the non-collocated
  case: it holds the rounding, ±half a count on the line. For the collocated ball screw the true
  contour error is about +0.05 to +0.09 µm, while the controller measures about −0.08 to +0.08 µm.
  The springs give way, and the motor encoder does not see it.

Check against the maker before you trust these numbers: the delay, the coil of the BLDC, and the
current loop tuning of a real drive.

### The two controllers, at 10 kHz (encoder 0.1 µm)

These results were made at 10000 Hz, with a stage of 2 kg and the line at 10 mm/min: the
model file defaults. The page now starts with the cascade, at 4000 Hz, with 20 kg and 1 mm/min.

| Case | Controller | Bandwidth | Lowest stiffness | Vibration at 400 Hz | Peak at the start of the cut | Chatter floor | Circle error | Line error, rms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Linear motor | single loop | f_b 287 Hz | 2.5 N/µm | 7.8 µm | 25.3 µm | 7.5 N/µm | −0.053 to 0.079 µm | 0.005 µm |
| Linear motor | cascade | f_v 678 Hz, f_p 226 Hz | 13.3 N/µm | 3.0 µm | 5.0 µm | 60 N/µm | −0.087 to 0.079 µm | 0.024 µm |
| Ball screw, collocated | single loop | f_b 102 Hz | 1.3 N/µm | 2.1 µm | 10.3 µm | 2.6 N/µm | −0.020 to 0.067 µm | 0.004 µm |
| Ball screw, collocated | cascade | f_v 61 Hz, f_p 20 Hz | 1.4 N/µm | 2.1 µm | 16.5 µm | 2.6 N/µm | −0.014 to 0.051 µm | 0.002 µm |
| Ball screw, non-collocated | single loop | f_b 73 Hz | 2.1 N/µm | 2.5 µm | 12.5 µm | 4.2 N/µm | −0.024 to 0.039 µm | 0.002 µm |
| Ball screw, non-collocated | cascade | f_v 62 Hz, f_p 21 Hz | 1.5 N/µm | 2.2 µm | 14.7 µm | 2.9 N/µm | −0.031 to 0.041 µm | 0.003 µm |

Circle Ø50 mm at 3000 mm/min, line at 10 mm/min. Exact feedforward.

- **For the linear motor the cascade is much stiffer.** Its velocity loop uses the derived velocity
  with almost no filter, so it adds damping right up to the loop rate. It reaches 678 Hz (f_s/15)
  against 287 Hz (f_s/35) for the fixed shape of the single loop, and five times the lowest
  stiffness. Part of this is the shape of the single loop (lead at f_b/3, low pass at 4·f_b), which
  was never optimised.
- **The price is encoder noise.** One count per sample is 1 mm/s of velocity, and Vp is 8250 N·s/m,
  so one count changes the force by about 8 N. On the slow line the stage then shakes with
  0.024 µm rms, five times more than with the single loop. A lower output filter or a finer
  encoder reduces it; the tuning here does not include noise.
- **For the ball screw the two controllers are about equal.** The resonances set the limit, not
  the controller. The cascade is a little softer when the cut starts and against chatter for the
  linear encoder.
- **Without rounding, both controllers follow the circle and the line almost exactly**, thanks to
  the feedforward. The collocated ball screw keeps 11 nm: its springs give way under the
  0.1 m/s² centripetal acceleration, and the motor encoder does not see it.
- **With 0.1 µm rounding, the errors are a fraction of a count**, mostly noise from the rounding.
- **The error has no steps of one count, because the model has no friction.** A new count changes
  only the measured position; the stage is a mass and cannot jump. The feedforward gives the force
  for the path, and at constant speed without friction that force is zero, so the stage moves on by
  itself. The feedback sees only a saw tooth of ±half a count, and the stage swings back and forth
  over the edge of a count, by about one count from peak to peak. At 4000 Hz and 1 mm/min the
  derived velocity is 0 for 24 samples and then 0.4 mm/s for one sample. The force follows this
  noise (about ±1.4 N for a linear motor of 2 kg with the cascade, ±14 N at 20 kg), but the mass makes a force pulse of one sample into
  a very small movement. With friction, the stage would stick between counts until the integrator
  breaks it free: those are the steps with overshoot that a real machine shows.
- **Standard feedforward (Vcff = 0)** leaves a radial error of about −0.05 µm on the circle for the
  ball screw: the integrator force m_tot·(Vi/Vp)·v changes direction around the circle, and the
  slower position loop does not push it back fully. For the linear motor the stiff position loop
  hides it.

### The single-loop controller

Results at 10000 Hz and 2 kg, the other inputs at their defaults (no encoder rounding; with 0.1 µm the vibration and the peaks change by less
than 1 %):

| Case | f_b | Limited by | Sensitivity peak (worst plant) | Gain margin (worst plant) | Vibration at 400 Hz | Peak at the start of the cut | Lowest stiffness |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Linear motor | 287 Hz | Sensitivity peak | 6.0 dB | 11.3 dB | 7.8 µm | 25.3 µm | 2.5 N/µm |
| Ball screw, collocated | 102 Hz | Sensitivity peak and gain margin, coupling mode −15 % | 6.0 dB | 6.2 dB | 2.1 µm | 10.3 µm | 1.3 N/µm |
| Ball screw, non-collocated | 73 Hz | Phase margin at the stage mode, both modes −15 % | 5.1 dB | 12.4 dB | 2.5 µm | 12.5 µm | 2.1 N/µm |

- **All three bandwidths are lower than with the old rule (30° phase margin only).** The old rule
  gave 431, 290 and 127 Hz. Those loops had a sensitivity peak of 6.8, 13.9 and 5.4 dB, and the
  collocated one only 2.4 dB gain margin. They would not work on a real machine.
- **The linear motor drops from 431 to 287 Hz.** Its loop is limited by the loop rate only. The old
  30° loop came 0.46 away from −1, just below the 0.5 the rule asks. So f_b = f_s/35 now.
- **The ball screw drops to about a third of its old bandwidth.** Two things add up. The new rules
  do not let a resonance come near |C·G| = 1 with a poor phase. And the damping ratios are lower:
  0.02 in place of 0.1 and 0.05, so the resonance peaks are 2 to 5 times higher.
- **Collocated: the coupling mode sets the limit (102 Hz).** When the coupling is 15 % softer than
  planned, its peak comes closest to −1.
- **Non-collocated: the stage mode sets the limit (73 Hz).** The linear encoder sees the stage
  bounce with a further 180° of phase lag. Just above 73 Hz, the peak of the stage mode crosses
  |C·G| = 1 with too little phase margin.
- **The ball screw still moves the stage less at 400 Hz** (2.1 and 2.5 µm against 7.8 µm), because
  its large inertia takes much of the cut. It also moves less when the cut starts (10 and 13 µm
  against 25 µm). But at its weakest frequency it is less stiff than the linear motor (1.3 and
  2.1 N/µm against 2.5 N/µm).
- **Collocated: the stage does not come back to zero.** The integrator holds the motor still, but
  the coupling and the axial spring give way under the mean force. At 50 N the stage stays
  1.6 µm off: F_mean·(1/k_c + 1/k_a).
- **A faster loop only helps the linear motor.** At 40 kHz the linear motor reaches f_b = 1.15 kHz
  and 40 N/µm. The ball-screw cases stay at 104 and 73 Hz. The resonances, not the sampling, are the
  limit.
- **The damping ratios matter a lot, and they are estimates.** With 0.01 on both springs the
  ball-screw bandwidths fall to 79 and 56 Hz. With 0.03 on the coupling and 0.05 on the axial
  spring they rise to 120 and 107 Hz. Measure the drive before trusting these numbers.
- **The spread costs about 15 %.** Without it (resonances exactly as modelled) the ball-screw
  bandwidths would be 120 and 86 Hz.
- **The nut position matters.** With the nut 100 mm from the fixed bearing, the shaft is almost four
  times stiffer. The vibration at 400 Hz falls to 1.2 and 1.4 µm, and the lowest stiffness rises to
  2.0 and 3.1 N/µm.
- **A stiffer nut helps less than expected.** With TBI's 32 kgf/µm (314 N/µm) in place of HIWIN's
  value, the vibration at 400 Hz is 1.6 and 1.8 µm. The shaft and the bearing are now the soft parts.

Chatter at the defaults. The depth that is stable at every speed, relative to the collocated ball
screw:

| Case | min Re G | At | −1/min Re G | Relative |
| --- | --- | --- | --- | --- |
| Linear motor | −0.133 µm/N | 365 Hz | 7.54 N/µm | 2.87 |
| Ball screw, collocated | −0.381 µm/N | 658 Hz | 2.62 N/µm | 1.00 |
| Ball screw, non-collocated | −0.240 µm/N | 660 Hz | 4.16 N/µm | 1.59 |

- **The linear motor allows about 2.9 times the depth of the collocated ball screw before chatter.**
  Its weak point is just above its bandwidth. The ball screw is weakest at the stage mode on the
  axial spring (646 Hz nominal), where little damping leaves a deep negative real part.
- **The linear encoder helps against chatter (1.59).** The loop still sees the stage mode, so it
  damps it a little. The motor encoder does not see it.
- **The damping ratios decide the answer.** With 0.01 on both springs the linear motor is 5.9 times
  better and the non-collocated case 1.67 times. With 0.03 and 0.05 the linear motor is only 1.09
  times better and the non-collocated case 1.38 times. The linear motor does not change; only the
  ball screw does.
- **The nut near the fixed bearing** (100 mm) makes the ball screw stiffer: the linear motor is then
  2.0 times better, the non-collocated case 1.64 times.
- **A faster loop only helps the linear motor.** At 40 kHz it reaches 121 N/µm, 45 times the
  collocated ball screw, which stays at 2.65 N/µm.
- These numbers are for the stage alone. The tool and the spindle are in series with it. If they
  are softer than the stage, they set the chatter limit, and the drives come closer together.

For the linear motor alone:

- **The loop rate sets the bandwidth, not the mass.** The controller shape is fixed, so the
  continuous loop has the same sensitivity peak at any bandwidth. The sampling lag adds to it. So
  f_b = f_s/35 (287 Hz at 10 kHz), with 32.6° phase margin and 11.3 dB gain margin. A heavier stage
  only needs a larger K. The stiffness scales with m·(2πf_b)². The lowest stiffness is about 0.38 of
  that, just below f_b.
- **The controller pushes up to 1.8 times as hard as the cut, near f_b.** The force ratio is about 1
  well below f_b, where the controller takes the whole force. It peaks at 1.81 N/N at 254 Hz. Above
  f_b it falls, and the mass takes the force. At the defaults (400 Hz) the controller swings ±65 N
  against a ±50 N cut. When the cut starts it reaches 131 N, with the mean force.
- **The controller power stays small**: 1.0 W peak at 400 Hz. Its mean is −0.29 W: the controller
  takes energy out of the stage, like a damper. This is mechanical power only. The motor heat
  depends on the current, so on the force, and it is not in the model.

| Linear motor | f_b | Vibration at 400 Hz | Peak at the start of the cut | Lowest stiffness |
| --- | --- | --- | --- | --- |
| Defaults | 287 Hz | 7.8 µm | 25.3 µm | 2.5 N/µm |
| Mass 10 kg | 287 Hz | 1.6 µm | 5.1 µm | 12.5 N/µm |
| Loop rate 40 kHz | 1146 Hz | 1.25 µm | 2.0 µm | 40 N/µm |

## Sources for the cascade controller

Read on 2026-11-27, from `modules/copley/docs/datasheets/` in the
[refaqt/stoq](https://github.com/refaqt/stoq) repository.

| Point | Source | What it says |
| --- | --- | --- |
| Position loop | CME User Guide 16-01157 Rev05, §12.5 and §12.6.1 to §12.6.4 | Velocity command = Gain Multiplier · (Pp·e + Pi·∫e + Pd·de/dt + Vff·profile velocity + Aff·profile acceleration). Vff 16384 = 100 % |
| Velocity loop | Same, §12.4.1 and §12.4.5 | Input filter, error against "Feedback (Derived Velocity)", Vp and Vi, output filter, current command. The velocity feedback always comes from the motor encoder |
| Vcff | Same, §12.2, velocity loop table | "The input command to the velocity loop (after limiting) is scaled by this value and added to the output of the velocity loop." No range is given |
| Velocity filters | Same, §17.3.1; Xenus Plus User Guide 16-01344 Rev08, §2.2.5 | The velocity filter tab "has no effect on the servo loops". The loop has an input and an output filter: one pole, two-pole Butterworth or a custom biquad |
| Defaults and loop rates | Xenus Plus User Guide, specifications | Velocity loop output filter default 200 Hz low pass. Current loop 16 kHz, velocity and position loops 4 kHz |

Not confirmed in these documents: that the derived velocity is exactly the change per sample, the
type of the default 200 Hz filter, whether the output filter comes before or after Vcff is added,
and whether Vcff can be negative.

## Sources for the current loop

Read on 2026-11-30, from `modules/stoq/modules/copley/docs/datasheets/` and
`modules/stoq/modules/maxwell/docs/datasheets/` (the stoq submodule).

| Point | Source | What it says |
| --- | --- | --- |
| Controller type | CME User Guide 16-01157 Rev05, §12.1.3, §12.1.7, §12.1.8; Xenus Plus User Guide 16-01344 Rev08, §2.2.4 | PI: Cp on the current error, Ci on the sum of the error. The output sets the PWM duty. A limiter comes before the sum |
| Loop rates | XEC data sheet 16-01435 Rev04, "Digital control"; Xenus Plus User Guide §3.4 | Current loop 16 kHz (62.5 µs), velocity and position loops 4 kHz (250 µs) |
| PWM and bus | Xenus Plus User Guide p. 69; XEC data sheet | 16 kHz centre-weighted PWM, space vector. "Changes in bus or mains voltage do not affect bandwidth" |
| Bandwidth | CME §12.1.1 step 10; Xenus Plus §3.4 | "Typical bandwidth value is 1.2kHz ± 200 Hz"; small signal bandwidth "> 2 kHz (tuning and load impedance dependent)" |
| Motor data | CME §6.1.3 and §6.1.5 | Resistance and inductance line to line are "used for calculating the initial current loop tuning values". The formula is not published |
| MK21 coil | MAXWELL MK2 iron core linear motor data sheet | Kf 92.5 N/A rms; R 13.8 Ω at 25 °C and 19.0 Ω at 120 °C, line to line; L 64.0 mH line to line; τe 4.6 ms; Ke 53.4 V rms/(m/s) line to line |

Not confirmed: the computation delay, the formula of CME "Calculate", and the units of Cp and Ci.
The page uses V/A and V/(A·s).

## Sources for the axial stiffness

Checked on 2026-09-28.

| Value | Source | Condition |
| --- | --- | --- |
| Root diameter 13.324 mm | [HIWIN Ballscrew Technical Information](https://www.hiwin.com/wp-content/uploads/Ballscrew-Catalog.pdf), 16-5 nut tables (RD column) | |
| Nut 12 kgf/µm = 118 N/µm | Same catalogue, FSI type, 16-5T4 | "Axial load is 30 % of dynamic load rating without preload" |
| Nut 32 kgf/µm = 314 N/µm | [TBI Motion Ball Screw catalogue](https://www.tuli.si/files/TBI_Ball_Screw_EN_2018.pdf), page C71, SFNU01605-4 | Not stated. Not used as the default |
| Bearing 10.6 kgf/µm = 104 N/µm | [TBI BK series sheet (Anaheim Automation)](https://anaheimautomation.com/media/anaheim/files/manuals/linearcomponents/L011175_-_TBI_Support_Unit_BK_Series.pdf), BK12 row | The column heading in the sheet is unclear. The unit, kgf/µm, shows it is a stiffness. Check with the maker |
| E = 2.1·10⁴ kgf/mm² (206 GPa), shaft formula δ = P·L₀/(A·E) | TBI catalogue, page C21 | Fixed-supported: only the shaft between the fixed bearing and the nut |

## Sources for the damping ratios

Checked on 2026-09-28. No maker of couplings or ball screws publishes a damping ratio, so both
values are estimates. Use the range, not the single number, when you judge a result.

| Value | Source | Note |
| --- | --- | --- |
| Coupling ζ = 0.02, range 0.01 to 0.03 | [Machine Design, "Servocoupling dynamics"](https://www.machinedesign.com/mechanical-motion-systems/article/21832369/motion-design-101-servocoupling-dynamics); [Design World, "Servomotor couplings: stiffness, damping, hunting"](https://www.designworldonline.com/servomotor-couplings-stiffness-damping-hunting-and-stabilization-considerations/) | Metal bellows and disc couplings are all metal, and their damping is "minimal at best". Only elastomer couplings damp well. No number is given. 0.01 to 0.03 is the usual range for bolted steel parts. |
| Axial ζ = 0.02, range 0.01 to 0.05 | [Measured axial mode of a ball-screw test stand, 349 Hz, loss factor 0.04](https://www.researchgate.net/figure/Measured-axial-mode-shape-of-the-large-ball-screw-test-stand-at-349-Hz-with-loss-factor_fig5_245372959) | A loss factor η is about 2ζ, so ζ ≈ 0.02. The full paper could not be opened. Other studies of feed drives report 0.02 to 0.1; the high end includes friction in the guides, which this model does not have. |

The old values, 0.1 and 0.05, came from no source. They were too high, and they made the ball screw
look better than it is.

## Limits

- Linear motor: one rigid mass. No resonances, no friction, no guide stiffness.
- Ball screw: the screw does not twist, and its inertia sits in one point. No backlash, no
  friction, no stiffness of the table or of the nut mounting.
- The nut stiffness is the catalogue value at 30 % of the load rating. A nut without preload is
  softer at the small forces on this page, and it can lose contact when the force changes sign. A
  preloaded nut is stiffer.
- One damping ratio per spring. Each is exact only when the other spring is rigid.
- The force is one sine plus a mean. A real cut also has harmonics of the tooth frequency.
- No sensor noise apart from the encoder rounding, no force or torque limit on the motor, no voltage
  limit in the current loop, no PWM ripple, no current sensor filter. The current loop is tuned on the
  coil held still; the outer loops see the back EMF.
- The ball-screw coil is a placeholder (the MK21 coil). The BLDC has no data sheet yet.
- The motor encoder of the ball screw has the same resolution, in linear terms, as the linear
  encoder. For a 5 mm pitch and 0.1 µm this is 50 000 counts per revolution.
- The tuning ignores the encoder noise. The cascade ratios are fixed; a real drive is tuned with its
  own filters, often with a lower output filter (the Xenus Plus default is 200 Hz).
- The cascade runs both loops at the loop rate of the page, like the Copley Xenus Plus (4 kHz). The
  current loop runs at its own rate.
- The structure follows the Copley manuals, but Copley's own units for the gains (for example
  Vff 16384 = 100 %) are not used. The page gives the gains in SI units.
- The vibration charts use a cut that does not react to the motion. The chatter chart uses a cut
  that does, in one direction only, with no process damping (the extra damping of the cut at low
  speed) and without the compliance of the tool and spindle.
- The chatter lobes stop at a chatter frequency of 0.98 · f_s/2. The compliance is taken at the
  samples; between samples the stage moves a little more.
