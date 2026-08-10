// app.js - Continuous Physics Simulation Engine (Material 3 Compliant)

// Initial Physical States
let state = {
  status: "NORMAL", // NORMAL, DEGRADING, WARNING, CRITICAL, FLUSHING, RECOVERED
  rpm: 1800.0,
  temperature: 32.8,
  viscosity: 85.0,
  friction: 0.05,
  k_cool: 0.015,
  t_amb: 22.0,
  dt: 0.1, // integration step
};

// Simulation Constants
const WARNING_TEMP = 55.0;
const CRITICAL_TEMP = 85.0;

// Chart history values
let tempHistory = Array(35).fill(32.8);

// Hold-to-Confirm parameters
let holdTimer = null;
let holdDuration = 2000; // 2 seconds
let holdCounter = 0; // accumulated milliseconds
const HOLD_INTERVAL = 50; // increment step
const DASH_ARRAY_MAX = 534; // stroke-dasharray for svg circle r=85

// DOM element selections
const elStatusCard = document.getElementById("status-card");
const elStatusIcon = document.getElementById("status-icon");
const elStatusText = document.getElementById("status-text");
const elRpmValue = document.getElementById("rpm-value");
const elRpmFill = document.getElementById("rpm-fill");
const elViscosityValue = document.getElementById("viscosity-value");
const elViscosityFill = document.getElementById("viscosity-fill");
const elGaugeFill = document.getElementById("gauge-fill");
const elGaugeText = document.getElementById("gauge-text");
const elTempTrendVal = document.getElementById("temp-trend-val");
const elChartContainer = document.getElementById("chart-bars-container");
const elHoldBtn = document.getElementById("hold-confirm-btn");
const elHoldProgress = document.getElementById("hold-progress-fill");
const elBtnText = document.getElementById("btn-text");
const elBtnSubtext = document.getElementById("btn-subtext");
const elAgentCot = document.getElementById("agent-cot");

const elFlowNode1 = document.getElementById("flow-node-1");
const elFlowNode2 = document.getElementById("flow-node-2");
const elFlowNode3 = document.getElementById("flow-node-3");
const elFlowDetail1 = document.getElementById("flow-detail-1");
const elFlowDetail2 = document.getElementById("flow-detail-2");
const elFlowDetail3 = document.getElementById("flow-detail-3");
const elFlowBadge1 = document.getElementById("flow-badge-1");
const elFlowBadge2 = document.getElementById("flow-badge-2");
const elFlowBadge3 = document.getElementById("flow-badge-3");

const btnSpeedup = document.getElementById("sim-speedup-btn");
const btnReset = document.getElementById("sim-reset-btn");

// Continuous Simulation Step (Newton-Euler thermodynamics)
function stepPhysics() {
  // 1. Viscosity loss under oil degradation
  if (state.status === "DEGRADING" || state.status === "WARNING" || state.status === "CRITICAL") {
    state.viscosity = Math.max(8.0, state.viscosity - 0.25 * state.dt);
    state.friction = Math.min(0.45, state.friction + 0.003 * state.dt);
  } else if (state.status === "FLUSHING") {
    state.viscosity = Math.min(85.0, state.viscosity + 15.0 * state.dt);
    state.friction = Math.max(0.02, state.friction - 0.12 * state.dt);
    state.k_cool = 0.08; // High dissipation during flush
  } else if (state.status === "RECOVERED") {
    state.viscosity = Math.min(85.0, state.viscosity + 1.0 * state.dt);
    state.friction = Math.max(0.04, state.friction - 0.01 * state.dt);
    state.k_cool = 0.02; // Settled cooling
  }

  // 2. Thermodynamic temperature calculation (Euler Step)
  let dT_dt = state.friction * Math.pow(state.rpm / 1000.0, 2) - state.k_cool * (state.temperature - state.t_amb);
  state.temperature += dT_dt * state.dt;

  // Enforce realistic bounds
  state.temperature = Math.max(22.0, Math.min(115.0, state.temperature));

  // 3. State-Machine Evaluation
  updateScenarioState();

  // 4. GUI Rendering
  updateUI();
}

// Scenario State Evaluator
function updateScenarioState() {
  if (state.status !== "FLUSHING" && state.status !== "RECOVERED") {
    if (state.temperature >= CRITICAL_TEMP) {
      state.status = "CRITICAL";
    } else if (state.temperature >= WARNING_TEMP) {
      state.status = "WARNING";
    } else if (state.status === "DEGRADING") {
      // Stay degrading unless warning thresholds are hit
    } else {
      state.status = "NORMAL";
    }
  } else if (state.status === "FLUSHING") {
    if (state.temperature <= 42.0) {
      state.status = "RECOVERED";
    }
  } else if (state.status === "RECOVERED") {
    if (state.temperature <= 34.0) {
      // Completely settled
      state.status = "NORMAL";
      state.k_cool = 0.015;
      state.friction = 0.05;
    }
  }
}

// Render dynamic DOM updates
function updateUI() {
  // Sync background body class for ambient glow styling
  document.body.className = "state-" + state.status.toLowerCase();

  // Update Live Telemetry Readings
  elRpmValue.innerText = `${state.rpm.toFixed(1)} RPM`;
  elViscosityValue.innerText = `${state.viscosity.toFixed(1)}%`;
  elGaugeText.innerText = `${state.temperature.toFixed(1)}°C`;
  elTempTrendVal.innerText = `${state.temperature.toFixed(1)}°C`;

  // Progress Bar fills
  elRpmFill.style.width = `${(state.rpm / 3000.0) * 100}%`;
  elViscosityFill.style.width = `${state.viscosity}%`;

  // Viscosity Fill state coloring
  elViscosityFill.className = "meter-fill";
  if (state.viscosity < 25.0) {
    elViscosityFill.classList.add("fill-critical");
  } else if (state.viscosity < 50.0) {
    elViscosityFill.classList.add("fill-warning");
  } else {
    elViscosityFill.classList.add("fill-normal");
  }

  // Update Status Box & Gauges according to state
  elStatusCard.className = "status-card";
  elGaugeFill.className = "gauge-fill-stroke";
  elTempTrendVal.className = "trend-value";

  if (state.status === "CRITICAL" || (state.status === "FLUSHING" && state.temperature > CRITICAL_TEMP)) {
    elStatusCard.classList.add("state-critical");
    elStatusIcon.innerText = "⚠";
    elStatusText.innerText = "CRITICAL COCKPIT ALERT";
    elGaugeFill.classList.add("critical");
    elTempTrendVal.classList.add("critical");
  } else if (state.status === "WARNING" || (state.status === "FLUSHING" && state.temperature > WARNING_TEMP)) {
    elStatusCard.classList.add("state-warning");
    elStatusIcon.innerText = "⚡";
    elStatusText.innerText = "OUT OF TOLERANCE";
    elGaugeFill.classList.add("warning");
    elTempTrendVal.classList.add("warning");
  } else {
    elStatusCard.classList.add("state-normal");
    elStatusIcon.innerText = "✓";
    elStatusText.innerText = state.status === "FLUSHING" ? "RECOVERY ACTIVE" : (state.status === "RECOVERED" ? "STABILIZED" : "NORMAL");
    elGaugeFill.classList.add("normal");
    elTempTrendVal.classList.add("normal");
  }

  // Dial Gauge SVG dash offset adjustment (representing 0 to 120°C scale)
  let percentage = Math.min(1.0, state.temperature / 120.0);
  let dashOffset = DASH_ARRAY_MAX - (percentage * DASH_ARRAY_MAX);
  elGaugeFill.style.strokeDashoffset = dashOffset;

  // Enable/Disable and style Hold-To-Confirm Button
  if (state.status === "CRITICAL" || state.status === "WARNING") {
    elHoldBtn.disabled = false;
    elHoldBtn.className = "hold-confirm-button ready-state";
    elBtnText.innerText = "HOLD_TO_FLUSH";
    elBtnSubtext.innerText = "PRESS AND HOLD 2S";
  } else if (state.status === "FLUSHING") {
    elHoldBtn.disabled = true;
    elHoldBtn.className = "hold-confirm-button flushing-state";
    elBtnText.innerText = "FLUSHING";
    elBtnSubtext.innerText = "INJECTING COLD LUBE";
  } else if (state.status === "RECOVERED") {
    elHoldBtn.disabled = true;
    elHoldBtn.className = "hold-confirm-button disabled-state";
    elBtnText.innerText = "STABILIZED";
    elBtnSubtext.innerText = "COOLING CONTINUES";
  } else {
    elHoldBtn.disabled = true;
    elHoldBtn.className = "hold-confirm-button disabled-state";
    elBtnText.innerText = "LOCK_ACTIVE";
    elBtnSubtext.innerText = "NORMAL PARAMETERS";
  }

  // Update Simulated Agent CoT feed
  updateAgentLog();

  // Update Flow Nodes on bottom journey
  updateJourneyFlowNodes();

  // Record trend history and draw charts
  tempHistory.push(state.temperature);
  tempHistory.shift();
  drawTrendBars();
}

// Draw dynamic vertical history charts
function drawTrendBars() {
  elChartContainer.innerHTML = "";
  tempHistory.forEach((temp) => {
    let heightPercent = Math.max(5, (temp / 120.0) * 100);
    const bar = document.createElement("div");
    bar.className = "chart-bar";
    bar.style.height = `${heightPercent}%`;

    if (temp >= CRITICAL_TEMP) {
      bar.classList.add("bar-critical");
    } else if (temp >= WARNING_TEMP) {
      bar.classList.add("bar-warning");
    }
    elChartContainer.appendChild(bar);
  });
}

// Agent CoT feed based on state
function updateAgentLog() {
  let text = "";
  switch (state.status) {
    case "NORMAL":
      text = "Observation: Bearing temperature stable at " + state.temperature.toFixed(1) + "°C. Heat generation in balance with dissipation coefficients. No operator mitigation required.";
      break;
    case "DEGRADING":
      text = "Observation: Sudden shearing friction spike detected. Viscosity loss initiated. Temperature is starting to rise. Recommending close observation of rotor thermal delta.";
      break;
    case "WARNING":
      text = "Observation: Thermal bounds exceeded at " + state.temperature.toFixed(1) + "°C. Est. Seize: 9 Minutes. Recommendation: Prepare for Emergency Bypass Flushing. Holding safety lock open.";
      break;
    case "CRITICAL":
      text = "⚠ CRITICAL WARNING: Rotor temperature reached " + state.temperature.toFixed(1) + "°C. Bearings near thermal run-away point. Est. Seize: 4 Minutes! Action Required: EXECUTE REMOTE COLD LUBRICANT FLUSH IMMEDIATELY.";
      break;
    case "FLUSHING":
      text = "Mitigation Active: Injecting high-pressure cold lubricant flush. Dissipation coefficient (k_cool) boosted to 0.08. Viscosity rising. Rapid thermal decay observed. Monitoring stability.";
      break;
    case "RECOVERED":
      text = "Verification: Rotor bearings stabilized to safety range. Temperature successfully cooled. Monitoring continuous cooling loop back to target baseline.";
      break;
  }
  elAgentCot.innerText = text;
}

// Sync bottom journey flow nodes with simulation state
function updateJourneyFlowNodes() {
  // Clear all states
  elFlowNode1.className = "flow-node";
  elFlowNode2.className = "flow-node";
  elFlowNode3.className = "flow-node";

  if (state.status === "NORMAL" && state.temperature < WARNING_TEMP) {
    elFlowNode1.classList.add("active-step");
    elFlowDetail1.innerText = "System Normal";
    elFlowBadge1.className = "flow-badge badge-success";
    elFlowBadge1.innerText = "IN-LIMITS";

    elFlowDetail2.innerText = "Uncalculated";
    elFlowBadge2.className = "flow-badge";
    elFlowBadge2.innerText = "PENDING";

    elFlowDetail3.innerText = "Safety Lock Active";
    elFlowBadge3.className = "flow-badge";
    elFlowBadge3.innerText = "LOCKED";
  } else if (state.status === "DEGRADING" || state.status === "WARNING" || state.status === "CRITICAL") {
    elFlowNode1.className = "flow-node";
    elFlowDetail1.innerText = "Anomaly Alert Ingested";
    elFlowBadge1.className = "flow-badge badge-critical";
    elFlowBadge1.innerText = "INGESTED";

    elFlowNode2.classList.add("active-step");
    if (state.status === "CRITICAL") {
      elFlowNode2.className = "flow-node critical-step";
    }
    elFlowDetail2.innerText = "Seize Prediction Active";
    elFlowBadge2.className = state.status === "CRITICAL" ? "flow-badge badge-critical" : "flow-badge badge-warning";
    elFlowBadge2.innerText = state.status === "CRITICAL" ? "RUN-AWAY RISK" : "THERMAL SPIKE";

    elFlowDetail3.innerText = state.status === "CRITICAL" ? "Mitigation Ready" : "Lube Lock Engaged";
    elFlowBadge3.className = "flow-badge";
    elFlowBadge3.innerText = state.status === "CRITICAL" ? "READY" : "LOCKED";
  } else if (state.status === "FLUSHING" || state.status === "RECOVERED") {
    elFlowDetail1.innerText = "Alert Ingested";
    elFlowBadge1.className = "flow-badge badge-critical";
    elFlowBadge1.innerText = "RESOLVED";

    elFlowDetail2.innerText = "Thermal Spike Handled";
    elFlowBadge2.className = "flow-badge badge-success";
    elFlowBadge2.innerText = "STABILIZED";

    elFlowNode3.classList.add("active-step");
    elFlowDetail3.innerText = state.status === "FLUSHING" ? "Bypass Flushing Active" : "Turbine Recovered";
    elFlowBadge3.className = "flow-badge badge-success";
    elFlowBadge3.innerText = state.status === "FLUSHING" ? "INJECTING" : "COMPLETED";
  }
}

// Hold-to-Confirm Timer Listeners
function startHolding() {
  if (elHoldBtn.disabled) return;
  holdCounter = 0;
  holdTimer = setInterval(() => {
    holdCounter += HOLD_INTERVAL;
    let ratio = Math.min(1.0, holdCounter / holdDuration);
    
    // Adjust stroke progress SVG ring
    let strokeOffset = DASH_ARRAY_MAX - (ratio * DASH_ARRAY_MAX);
    elHoldProgress.style.strokeDashoffset = strokeOffset;

    if (holdCounter >= holdDuration) {
      // Completed!
      clearInterval(holdTimer);
      holdTimer = null;
      executeMitigationFlush();
    }
  }, HOLD_INTERVAL);
}

function stopHolding() {
  if (holdTimer) {
    clearInterval(holdTimer);
    holdTimer = null;
  }
  // Smoothly reset progress circle
  holdCounter = 0;
  elHoldProgress.style.strokeDashoffset = DASH_ARRAY_MAX;
}

// Mitigation execution
function executeMitigationFlush() {
  state.status = "FLUSHING";
  updateUI();
}

// Button click/touch registers
elHoldBtn.addEventListener("mousedown", startHolding);
elHoldBtn.addEventListener("mouseup", stopHolding);
elHoldBtn.addEventListener("mouseleave", stopHolding);

elHoldBtn.addEventListener("touchstart", (e) => {
  e.preventDefault();
  startHolding();
});
elHoldBtn.addEventListener("touchend", (e) => {
  e.preventDefault();
  stopHolding();
});

// Interactive Sim Speedup buttons
btnSpeedup.addEventListener("click", () => {
  if (state.status === "NORMAL" || state.status === "RECOVERED") {
    state.status = "DEGRADING";
  }
});

btnReset.addEventListener("click", () => {
  state = {
    status: "NORMAL",
    rpm: 1800.0,
    temperature: 32.8,
    viscosity: 85.0,
    friction: 0.05,
    k_cool: 0.015,
    t_amb: 22.0,
    dt: 0.1,
  };
  tempHistory = Array(35).fill(32.8);
  stopHolding();
  updateUI();
});

// Start physics ticker loop (100ms interval for dt integration steps)
setInterval(stepPhysics, 100);

// Initial Render
updateUI();
drawTrendBars();
