








import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis, BarChart, Bar } from 'recharts';
import {
  Activity, AlertTriangle, Bell, CarFront, ChevronDown, CircleHelp, Clock3, Command,
  Gauge, LayoutDashboard, LogOut, MapPin, Menu, Moon, Radio, Settings, ShieldCheck,
  Siren, UserRound, Users, Video, Eye, Wind, Route, CalendarDays, Search, CheckCircle2,
  XCircle, CircleDot, Zap, ArrowUpRight, LockKeyhole, Mail, KeyRound, RefreshCw
} from 'lucide-react';

const nav = [
  {id:'overview',label:'Overview',icon:LayoutDashboard,group:'WORKSPACE'},
  {id:'driver',label:'Driver monitoring',icon:Eye,group:'WORKSPACE'},
  {id:'alcohol',label:'Alcohol monitoring',icon:Wind,group:'WORKSPACE'},
  {id:'road',label:'Road safety',icon:Route,group:'WORKSPACE'},
  {id:'emergency',label:'Emergency center',icon:Siren,group:'WORKSPACE'},
  {id:'analytics',label:'Analytics & reports',icon:Activity,group:'INSIGHTS'},
  {id:'validation',label:'Distance validation',icon:Activity,group:'INSIGHTS'},
];
const events = [
  {time:'14:02:18',type:'Lane departure',detail:'Right lane boundary crossed',level:'Warning',color:'amber'},
  {time:'13:48:06',type:'Driver glance',detail:'Driver looked away for 2.4 seconds',level:'Info',color:'blue'},
  {time:'13:21:42',type:'Speed threshold',detail:'Speed reached 68 km/h',level:'Warning',color:'amber'},
  {time:'12:55:10',type:'System check',detail:'All connected sensors responding',level:'Normal',color:'green'},
];
const trend = [
  {t:'08:00',speed:32,focus:94},{t:'09:00',speed:46,focus:91},{t:'10:00',speed:41,focus:96},
  {t:'11:00',speed:58,focus:88},{t:'12:00',speed:52,focus:92},{t:'13:00',speed:44,focus:95},{t:'14:00',speed:49,focus:93}
];
function Brand(){return <div className="brand"><div className="brand-mark"><Command size={21}/></div><div><b>SENTRA<span> ROVER</span></b><small>DRIVER SAFETY PLATFORM</small></div></div>}
function Status({children,tone='green'}){return <span className={'status '+tone}><i/>{children}</span>}
function Metric({label,value,unit,delta,icon:Icon,tone='blue',foot}){return <div className="metric panel"><div className="metric-top"><span>{label}</span><div className={'metric-icon '+tone}><Icon size={17}/></div></div><div className="metric-value">{value}<small>{unit}</small></div><div className="metric-foot"><span className="muted">{foot}</span><span className="delta">{delta}</span></div></div>}
function SectionTitle({eyebrow,title,desc,action}){return <div className="section-title"><div><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{desc}</p></div>{action}</div>}
function CameraPlaceholder({road=false}){return <div className={'camera '+(road?'road-camera':'driver-camera')}><div className="camera-grid"/><div className="camera-top"><span><span className="live-dot"/> LIVE PREVIEW</span><span>CAM-{road?'02':'01'} · DEMO FEED</span></div>{road?<div className="road-scene"><div className="horizon"/><div className="road-shape"/><div className="lane left"/><div className="lane right"/><div className="road-car"/><div className="detection-box"><span>LANE TRACKING</span></div></div>:<div className="face-scene"><div className="face"><div className="hair"/><div className="brow b1"/><div className="brow b2"/><div className="eye e1"/><div className="eye e2"/><div className="nose"/><div className="mouth"/></div><div className="landmark l1"/><div className="landmark l2"/><div className="landmark l3"/><div className="face-label">FACE DETECTED · 98.4%</div></div>}<div className="camera-bottom"><span>{road?'Forward-facing camera':'Cabin-facing camera'}</span><span><Radio size={12}/> STREAM SIMULATED</span></div></div>}
function Overview({setPage}){return <><SectionTitle eyebrow="COMMAND CENTER / OVERVIEW" title="Good afternoon, Operator." desc="Here is the current safety picture for your vehicle." action={<button className="btn secondary"><CalendarDays size={15}/> Today, Dec 01 <ChevronDown size={14}/></button>}/><div className="system-banner"><div className="banner-icon"><ShieldCheck size={22}/></div><div><b>Vehicle safety systems operational</b><p>All demo modules are online. Live hardware connection is not configured.</p></div><Status>DEMO MODE</Status></div><div className="metrics-grid"><Metric label="Vehicle speed" value="48" unit="km/h" delta="Within limit" icon={Gauge} foot="Configured limit: 60 km/h"/><Metric label="Driver attention" value="94" unit="%" delta="↑ 2.1%" icon={Eye} tone="purple" foot="Estimated attention score"/><Metric label="Safety events" value="03" unit="" delta="Today" icon={AlertTriangle} tone="amber" foot="2 warnings · 1 info"/><Metric label="System health" value="98" unit="%" delta="All modules" icon={Activity} tone="green" foot="Sensor connectivity demo"/> </div><div className="content-grid main-grid"><div className="panel camera-panel"><div className="panel-head"><div><h3>Driver monitoring</h3><p>Cabin camera · Facial landmark analysis</p></div><Status>ACTIVE</Status></div><CameraPlaceholder/><div className="mini-stats"><div><span>Eye aspect ratio</span><b>0.29</b><small>Open</small></div><div><span>Head pose</span><b>Forward</b><small>Within range</small></div><div><span>Drowsiness</span><b className="good-text">Low</b><small>Stable</small></div></div><button className="text-btn" onClick={()=>setPage('driver')}>Open driver monitoring <ArrowUpRight size={14}/></button></div><div className="panel"><div className="panel-head"><div><h3>Live vehicle telemetry</h3><p>Current trip · Sample values</p></div><button className="icon-btn"><RefreshCw size={15}/></button></div><div className="telemetry-list"><div><span><Gauge/> Speed</span><b>48 km/h</b></div><div><span><Route/> Lane position</span><b className="good-text">Centered</b></div><div><span><Wind/> Alcohol sensor</span><b className="good-text">No elevated reading</b></div><div><span><MapPin/> GPS signal</span><b>Strong · 9 satellites</b></div><div><span><Radio/> ESP32 connection</span><b className="good-text">Simulated online</b></div></div><div className="map-mini"><div className="map-roads"/><div className="map-pin"><MapPin size={19}/></div><div className="map-label">Yavatmal, Maharashtra <small>Illustrative location</small></div></div><button className="text-btn" onClick={()=>setPage('road')}>Open road safety <ArrowUpRight size={14}/></button></div></div><div className="content-grid lower-grid"><div className="panel"><div className="panel-head"><div><h3>Driving activity</h3><p>Vehicle speed throughout the day</p></div><span className="legend"><i/> Speed (km/h)</span></div><div className="chart"><ResponsiveContainer width="100%" height="100%"><AreaChart data={trend}><defs><linearGradient id="speedFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#29a9ff" stopOpacity={.25}/><stop offset="95%" stopColor="#29a9ff" stopOpacity={0}/></linearGradient></defs><CartesianGrid stroke="#23354a" strokeDasharray="3 5" vertical={false}/><XAxis dataKey="t" stroke="#75869a" tickLine={false} axisLine={false}/><YAxis stroke="#75869a" tickLine={false} axisLine={false}/><Tooltip contentStyle={{background:'#101e30',border:'1px solid #29405b',borderRadius:10,color:'#fff'}}/><Area type="monotone" dataKey="speed" stroke="#29a9ff" strokeWidth={2.5} fill="url(#speedFill)"/></AreaChart></ResponsiveContainer></div></div><div className="panel"><div className="panel-head"><div><h3>Recent safety events</h3><p>Latest system activity</p></div><button className="text-btn" onClick={()=>setPage('emergency')}>View all</button></div><div className="event-list">{events.slice(0,3).map((e,i)=><div className="event" key={i}><span className={'event-icon '+e.color}><AlertTriangle size={15}/></span><div><b>{e.type}</b><p>{e.detail}</p><small>{e.time}</small></div><span className={'event-level '+e.color}>{e.level}</span></div>)}</div></div></div></>}

function Driver({ telemetry, cameraStatus, apiError }) {
  const [cameraActive, setCameraActive] = useState(false);
  const [cameraMessage, setCameraMessage] = useState("Starting camera...");
  const [streamError, setStreamError] = useState(false);
  const [audioAlertsEnabled, setAudioAlertsEnabled] = useState(false);
  const lastSpokenAlertRef = useRef("");
  const lastSpokenAtRef = useRef(0);

  useEffect(() => {
    let mounted = true;

    const startCamera = async () => {
      try {
        const response = await fetch(
          "http://127.0.0.1:5000/api/camera/start",
          { method: "POST" }
        );

        const result = await response.json();

        if (!response.ok || result.ok === false) {
          throw new Error(result.error || "Could not start camera");
        }

        if (mounted) {
          setCameraActive(true);
          setCameraMessage("Waiting for camera to become ready...");
        }
      } catch (error) {
        if (mounted) {
          setCameraActive(false);
          setCameraMessage(error.message);
        }
      }
    };

    startCamera();

    return () => {
      mounted = false;
      fetch("http://127.0.0.1:5000/api/camera/stop", {
        method: "POST",
        keepalive: true
      }).catch(() => {});
    };
  }, []);

  // Camera-specific values come from /api/camera/status.
  // Fall back to /api/telemetry for fields it already exposes.
  const live = (cameraStatus?.camera_status ?? telemetry?.camera_status) === "RUNNING";
  const drowsy = (cameraStatus?.drowsiness ?? telemetry?.drowsiness) === true;
  const distracted = (cameraStatus?.distraction ?? telemetry?.distraction) === true;
  const faceDetected = (cameraStatus?.face_detected ?? telemetry?.face_detected) === true;
  const ear = cameraStatus?.eye_aspect_ratio ?? telemetry?.eye_aspect_ratio;
  const headDirection = cameraStatus?.head_direction ?? "UNKNOWN";
  const calibrationStatus = cameraStatus?.calibration_status ?? "UNKNOWN";
  const relativeYaw = cameraStatus?.relative_yaw;
  const relativePitch = cameraStatus?.relative_pitch;
  const driverStatus = cameraStatus?.driver_status ?? telemetry?.driver_status ?? "WAITING";
  const cameraError = cameraStatus?.error ?? telemetry?.camera_error;
  const alertTitle = drowsy && distracted
    ? "DROWSINESS AND DISTRACTION DETECTED"
    : drowsy
    ? "DROWSINESS DETECTED"
    : distracted
    ? "DRIVER DISTRACTION DETECTED"
    : !faceDetected && live
    ? "DRIVER FACE NOT DETECTED"
    : "";
  const alertDetail = drowsy && distracted
    ? "Please keep your eyes open and look toward the road."
    : drowsy
    ? "Possible eye-closure event detected. Please stay alert."
    : distracted
    ? "A sustained head-direction change has been detected. Please look toward the road."
    : !faceDetected && live
    ? "The camera cannot currently confirm the driver's face."
    : "";

  useEffect(() => {
    if (!audioAlertsEnabled || !alertTitle || !("speechSynthesis" in window)) {
      if (!alertTitle) lastSpokenAlertRef.current = "";
      return;
    }

    const now = Date.now();
    const alertKey = `${drowsy ? "drowsy" : ""}-${distracted ? "distracted" : ""}-${!faceDetected && live ? "no-face" : ""}`;
    const cooldownMs = 8000;

    // Speak when the alert type changes, or repeat only after the cooldown.
    if (
      alertKey !== lastSpokenAlertRef.current ||
      now - lastSpokenAtRef.current >= cooldownMs
    ) {
      const message = drowsy && distracted
        ? "Warning. Driver drowsiness and distraction detected. Please stop safely."
        : drowsy
        ? "Warning. Possible driver drowsiness detected. Please stop safely."
        : distracted
        ? "Warning. Driver distraction detected. Please look toward the road."
        : "Warning. Driver face not detected.";

      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(message);
      utterance.rate = 0.95;
      utterance.pitch = 1;
      utterance.volume = 1;
      window.speechSynthesis.speak(utterance);

      lastSpokenAlertRef.current = alertKey;
      lastSpokenAtRef.current = now;
    }
  }, [audioAlertsEnabled, alertTitle, drowsy, distracted, faceDetected, live]);

  useEffect(() => {
    if (live) {
      setCameraMessage("Camera connected successfully.");
      setStreamError(false);
    }
  }, [live]);

  return (
    <>
      <SectionTitle
        eyebrow="MONITORING / DRIVER"
        title="Driver monitoring"
        desc="Live webcam stream with MediaPipe facial landmarks and eye monitoring."
        action={
          <div style={{ display: "flex", alignItems: "center", gap: "10px", flexWrap: "wrap" }}>
            <button
              type="button"
              className="btn secondary"
              onClick={() => {
                if (!audioAlertsEnabled && "speechSynthesis" in window) {
                  // User gesture allows the browser to begin speaking alerts.
                  window.speechSynthesis.cancel();
                }
                setAudioAlertsEnabled((enabled) => !enabled);
              }}
              aria-pressed={audioAlertsEnabled}
              title="Enable or mute spoken driver warnings"
            >
              {audioAlertsEnabled ? "Mute voice alerts" : "Enable voice alerts"}
            </button>
            <Status tone={apiError || cameraError ? "amber" : live ? "green" : "amber"}>
              {apiError ? "FLASK DISCONNECTED" : cameraError ? "CAMERA ERROR" : live ? "CAMERA LIVE" : "STARTING CAMERA"}
            </Status>
          </div>
        }
      />

      <div className="muted" style={{ marginBottom: "10px", fontSize: "12px" }}>
        Voice alerts: {audioAlertsEnabled ? "ON · repeats at most every 8 seconds while an alert remains active" : "OFF · click Enable voice alerts to allow spoken warnings"}
      </div>

      {alertTitle && (
        <div
          className="note-box warning"
          role="alert"
          aria-live="assertive"
          style={{
            display: "flex",
            alignItems: "center",
            gap: "12px",
            marginBottom: "18px",
            padding: "16px 18px",
            border: "1px solid #ef4444",
            background: "rgba(127, 29, 29, 0.24)",
            color: "#fecaca",
            borderRadius: "12px"
          }}
        >
          <AlertTriangle size={22} />
          <div>
            <b style={{ display: "block", marginBottom: "4px" }}>{alertTitle}</b>
            <span>{alertDetail}</span>
          </div>
        </div>
      )}

      <div className="content-grid driver-grid">
        <div className="panel">
          <div className="panel-head">
            <div>
              <h3>Live cabin camera</h3>
              <p>Camera starts automatically on this page</p>
            </div>
            <Status tone={live ? "green" : "amber"}>
              {live ? "LIVE" : "CONNECTING"}
            </Status>
          </div>

          <div className="live-camera-frame">
            {cameraActive && live && !streamError ? (
              <img
                src="http://127.0.0.1:5000/api/camera/stream"
                alt="Live SENTRA ROVER driver camera"
                onError={() => {
                  setStreamError(true);
                  setCameraMessage("Video stream failed. Check the Flask camera stream.");
                }}
              />
            ) : (
              <div className="camera-waiting">
                <Video size={34} />
                <b>
                  {!cameraActive
                    ? "Starting camera"
                    : !live
                    ? "Camera initializing"
                    : "Video stream unavailable"}
                </b>
                <span>{cameraMessage}</span>
              </div>
            )}

            <div className="live-camera-label">
              <span className="live-dot" />
              {live ? "LIVE WEBCAM" : "CAMERA INITIALIZING"}
            </div>
          </div>

          {(cameraError || streamError || (!cameraActive && cameraMessage)) && (
            <div className="note-box warning">
              {cameraError || cameraMessage}
            </div>
          )}

          <div className="camera-legend">
            <span><i className="dot green-dot" /> Eye landmarks</span>
            <span><i className="dot blue-dot" /> Face region</span>
            <span>Live MJPEG stream</span>
          </div>
        </div>

        <div className="panel">
          <div className="panel-head">
            <div>
              <h3>Driver state</h3>
              <p>Live values from MediaPipe and Flask</p>
            </div>
          </div>

          <div className="state-card">
            <div className="state-ring"><Eye size={25} /></div>
            <div>
              <span>ATTENTION STATUS</span>
              <h2>
                {!live
                  ? "Waiting for camera"
                  : !faceDetected
                  ? "No face detected"
                  : drowsy && distracted
                  ? "Drowsy + distracted"
                  : drowsy
                  ? "Drowsy"
                  : distracted
                  ? "Distracted"
                  : "Attentive"}
              </h2>
              <Status tone={drowsy || distracted ? "amber" : live && faceDetected ? "green" : "amber"}>
                {!live ? "WAITING" : !faceDetected ? "NO FACE" : drowsy || distracted ? "WARNING" : "NORMAL"}
              </Status>
            </div>
          </div>

          <div className="signal-row">
            <span>Eye aspect ratio (EAR)</span>
            <b>
              {ear !== undefined && ear !== null && faceDetected
                ? Number(ear).toFixed(3)
                : "--"}
            </b>
            <div className="progress">
              <i style={{
                width: `${faceDetected ? Math.max(0, Math.min(100, (Number(ear) || 0) / 0.5 * 100)) : 0}%`
              }} />
            </div>
          </div>

          <div className="signal-row">
            <span>Face detection</span>
            <b>{faceDetected ? "Detected" : "Not detected"}</b>
          </div>

          <div className="signal-row">
            <span>Drowsiness</span>
            <b>{drowsy ? "Warning" : live && faceDetected ? "Normal" : "Waiting"}</b>
          </div>

          <div className="signal-row">
            <span>Head direction</span>
            <b>{faceDetected ? headDirection.replaceAll("_", " ") : "Waiting"}</b>
          </div>

          <div className="signal-row">
            <span>Distraction detection</span>
            <b>{!live || !faceDetected ? "Waiting" : distracted ? "Warning" : "Normal"}</b>
          </div>

          <div className="signal-row">
            <span>Calibration</span>
            <b>{calibrationStatus}</b>
          </div>

          <div className="signal-row">
            <span>Relative head pose</span>
            <b>{relativeYaw != null && relativePitch != null
              ? `Yaw ${Number(relativeYaw).toFixed(1)}° · Pitch ${Number(relativePitch).toFixed(1)}°`
              : "--"}</b>
          </div>

          <div className="signal-row">
            <span>Driver status</span>
            <b>{driverStatus}</b>
          </div>

          <div className="note-box warning">
            <AlertTriangle size={16} />
            Prototype monitoring only. Head-pose and eye-based alerts require further real-world validation and are not safety-certified.
          </div>
        </div>
      </div>

      <div className="panel">
        <div className="panel-head">
          <div>
            <h3>Detection configuration</h3>
            <p>Current prototype parameters</p>
          </div>
        </div>
        <div className="config-grid">
          <div><span>EAR threshold</span><b>0.25</b></div>
          <div><span>Closed-eye duration</span><b>1.5 seconds</b></div>
          <div><span>Face model</span><b>MediaPipe Tasks</b></div>
          <div><span>Camera lifecycle</span><b>Auto start / stop</b></div>
        </div>
      </div>
    </>
  );
}

function Alcohol({ telemetry, apiError }) {
  const [sending, setSending] = useState(false);
  const [message, setMessage] = useState("");

  const reading = Number(telemetry?.alcohol_sensor ?? 0);
  const status = telemetry?.alcohol_status ?? "NO_SIMULATED_DETECTION";

  const statusInfo = {
    NO_SIMULATED_DETECTION: { label: "No Simulated Detection", tone: "green" },
    SIMULATED_ALCOHOL_DETECTED: { label: "Simulated Alcohol Detected", tone: "amber" },
    HIGH_SIMULATED_READING: { label: "High Simulated Reading", tone: "red" }
  };

  const current = statusInfo[status] || { label: "Unknown", tone: "amber" };

  const simulate = async (value) => {
    setSending(true);
    setMessage("");
    try {
      const response = await fetch("http://127.0.0.1:5000/api/alcohol/simulate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reading: value })
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || "Simulation failed");
      setMessage(`Reading updated successfully: ${value}/100`);
    } catch (error) {
      setMessage(`Error: ${error.message}`);
    } finally {
      setSending(false);
    }
  };

  return (
    <>
      <SectionTitle
        eyebrow="MONITORING / ALCOHOL SENSOR"
        title="Alcohol Monitoring"
        desc="MQ-3 alcohol detection simulation and live telemetry."
        action={
          <Status tone={apiError ? "amber" : telemetry ? "green" : "amber"}>
            {apiError ? "API DISCONNECTED" : telemetry ? "FLASK CONNECTED" : "WAITING FOR DATA"}
          </Status>
        }
      />

      <div className="system-banner">
        <div className="banner-icon"><Wind size={22} /></div>
        <div>
          <b>MQ-3 Virtual Sensor Active</b>
          <p>Software simulation · ESP32 hardware not connected</p>
        </div>
        <Status tone="amber">SIMULATION MODE</Status>
      </div>

      <div className="metrics-grid">
        <Metric label="Sensor Reading" value={reading.toFixed(0)} unit="/100" delta="Virtual reading" icon={Wind} tone="purple" foot="Artificial simulation scale" />
        <Metric label="Detection Status" value={current.label} icon={ShieldCheck} tone={current.tone} foot="Simulation only" />
        <Metric label="Hardware" value="Not Connected" icon={Radio} tone="amber" foot="ESP32 + MQ-3 pending" />
        <Metric label="Calibration" value="Pending" icon={Settings} tone="blue" foot="Hardware calibration required" />
      </div>

      <div className="content-grid">
        <div className="panel">
          <div className="panel-head">
            <div><h3>Live Sensor Reading</h3><p>Data received from Flask backend</p></div>
            <Status tone={current.tone}>{current.label}</Status>
          </div>

          <div className="sensor-reading">
            <div>
              <span className="eyebrow">CURRENT SIMULATED READING</span>
              <strong>{reading.toFixed(0)}</strong>
              <small>Simulation scale · 0–100</small>
            </div>
            <div className="sensor-gauge">
              <div className="gauge-inner">
                <Wind size={25} />
                <b>{reading.toFixed(0)}</b>
                <small>Simulation</small>
              </div>
            </div>
          </div>

          <div className="progress">
            <i style={{
              width: `${Math.min(100, Math.max(0, reading))}%`,
              background: reading >= 60 ? "#ef4444" : reading >= 30 ? "#f59e0b" : "#22c55e"
            }} />
          </div>

          <div className="note-box warning">
            <AlertTriangle size={17} />
            This is a software simulation, not a BAC measurement or a certified breathalyser result.
          </div>
        </div>

        <div className="panel">
          <div className="panel-head">
            <div><h3>Simulation Controls</h3><p>Test different virtual sensor readings</p></div>
            <Status tone="amber">TEST MODE</Status>
          </div>

          <div className="check-list">
            <div><CheckCircle2 /> Flask API <b>{apiError ? "Disconnected" : telemetry ? "Connected" : "Waiting"}</b></div>
            <div><CheckCircle2 /> Virtual MQ-3 <b>Active</b></div>
            <div><XCircle /> Physical ESP32 <b className="warn-text">Pending</b></div>
          </div>

          <div className="simulation-buttons">
            <button className="btn secondary" disabled={sending || apiError} onClick={() => simulate(10)}>Normal · 10</button>
            <button className="btn secondary" disabled={sending || apiError} onClick={() => simulate(35)}>Medium · 35</button>
            <button className="btn danger" disabled={sending || apiError} onClick={() => simulate(75)}>High · 75</button>
          </div>

          {sending && <p className="muted">Updating sensor...</p>}
          {message && <div className="note-box">{message}</div>}
          {apiError && <div className="note-box warning">Flask backend is unavailable. Start your backend first.</div>}
        </div>
      </div>

      <div className="panel">
        <div className="panel-head">
          <div><h3>Sensor Information</h3><p>Current virtual sensor configuration</p></div>
          <Status tone="amber">SIMULATION</Status>
        </div>
        <div className="config-grid">
          <div><span>Sensor</span><b>MQ-3</b></div>
          <div><span>Mode</span><b>Virtual</b></div>
          <div><span>Reading</span><b>{reading.toFixed(0)}/100</b></div>
          <div><span>Status</span><b>{status}</b></div>
        </div>
      </div>
    </>
  );
}
function Road() {
  const [roadStatus, setRoadStatus] = useState({
    camera_status: "STOPPED",
    detected_objects: [],
    object_count: 0,
    error: null,
  });
  const [busy, setBusy] = useState(false);
  const [streamKey, setStreamKey] = useState(Date.now());

  const loadRoadStatus = async () => {
    try {
      const response = await fetch("http://127.0.0.1:5000/api/road-camera/status");
      if (!response.ok) throw new Error("Could not read road-camera status");
      setRoadStatus(await response.json());
    } catch (error) {
      setRoadStatus(old => ({ ...old, error: error.message }));
    }
  };

  useEffect(() => {
    loadRoadStatus();
    const timer = setInterval(loadRoadStatus, 1000);
    return () => clearInterval(timer);
  }, []);

  const controlRoadCamera = async (action) => {
    setBusy(true);
    try {
      const response = await fetch(
        `http://127.0.0.1:5000/api/road-camera/${action}`,
        { method: "POST" }
      );
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || `Could not ${action} road camera`);
      await loadRoadStatus();
      if (action === "start") setStreamKey(Date.now());
    } catch (error) {
      setRoadStatus(old => ({ ...old, error: error.message }));
    } finally {
      setBusy(false);
    }
  };

  const running = roadStatus.camera_status === "RUNNING" ||
                  roadStatus.camera_status === "STARTING";

  return (
    <>
      <SectionTitle
        eyebrow="MONITORING / ROAD"
        title="Road safety"
        desc="Live road camera and YOLO-based object detection."
        action={<Status tone={roadStatus.camera_status === "RUNNING" ? "green" : "amber"}>
          ROAD CAMERA · {roadStatus.camera_status}
        </Status>}
      />

      <div className="content-grid road-grid">
        <div className="panel">
          <div className="panel-head">
            <div>
              <h3>Forward road camera</h3>
              <p>Android DroidCam · YOLO11n object detection</p>
            </div>
            <Status tone={running ? "green" : "amber"}>
              {running ? "LIVE FEED" : "NOT STREAMING"}
            </Status>
          </div>

          <div style={{
            width: "100%", minHeight: 260, background: "#050b13",
            borderRadius: 12, overflow: "hidden", display: "flex",
            alignItems: "center", justifyContent: "center"
          }}>
            {running ? (
              <img
                key={streamKey}
                src={`http://127.0.0.1:5000/api/road-camera/stream?ts=${streamKey}`}
                alt="Live road camera with YOLO object detection boxes"
                style={{ display: "block", width: "100%", maxHeight: 520, objectFit: "contain" }}
              />
            ) : (
              <div style={{ padding: 32, textAlign: "center", color: "#9aabc0" }}>
                <Video size={34} style={{ marginBottom: 12 }} />
                <p>Road camera is stopped.</p>
                <small>Start the camera to view live detections.</small>
              </div>
            )}
          </div>

          <div style={{ display: "flex", gap: 10, marginTop: 16, flexWrap: "wrap" }}>
            <button
              className="btn primary"
              disabled={busy || running}
              onClick={() => controlRoadCamera("start")}
            >
              <Video size={15} /> {busy ? "Please wait..." : "Start camera"}
            </button>
            <button
              className="btn secondary"
              disabled={busy || !running}
              onClick={() => controlRoadCamera("stop")}
            >
              <XCircle size={15} /> Stop camera
            </button>
          </div>

          {roadStatus.error && (
            <div className="note-box" style={{ marginTop: 14 }}>
              Camera error: {roadStatus.error}
            </div>
          )}
        </div>

        <div className="panel">
          <div className="panel-head">
            <div>
              <h3>Detection summary</h3>
              <p>Objects identified in the latest camera frame</p>
            </div>
            <Status tone={running ? "green" : "amber"}>
              {running ? "UPDATING" : "WAITING"}
            </Status>
          </div>

          <div className="speed-display">
            <span>OBJECTS DETECTED</span>
            <strong>{roadStatus.object_count ?? 0}</strong>
            <small>in the latest frame</small>
          </div>

          {roadStatus.detected_objects?.length > 0 ? (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>OBJECT</th><th>CONFIDENCE</th><th>SIZE IN FRAME</th><th>ESTIMATED DISTANCE</th><th>STATUS</th></tr>
                </thead>
                <tbody>
                  {roadStatus.detected_objects.map((item, index) => (
                    <tr key={`${item.name}-${index}`}>
                      <td>{item.name}</td>
                      <td>
                        {item.confidence_percent ??
                          Math.round((item.confidence || 0) * 1000) / 10}%
                      </td>
                      <td>
                        {item.apparent_size || "—"}
                        {typeof item.frame_coverage_percent === "number" && (
                          <small style={{ display: "block", opacity: 0.7 }}>
                            {item.frame_coverage_percent}% of frame
                          </small>
                        )}
                      </td>
                      <td>
                        {typeof item.estimated_distance_meters === "number"
                          ? `${item.estimated_distance_meters} m`
                          : "Not available"}
                      </td>
                      <td>
                        <span className="event-level amber">
                          {(item.distance_status || "NOT_CALIBRATED").replaceAll("_", " ")}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="note-box">
              {running
                ? "No supported road objects detected in the latest frame."
                : "Start Camera 2 to see detected objects and confidence scores."}
            </div>
          )}

          <div className="note-box" style={{ marginTop: 14 }}>
            Apparent size describes how much of the image an object occupies.
            It is not a distance in metres and does not determine collision risk.
            Accurate distance estimation needs camera calibration and additional validation.
          </div>

          <div className="telemetry-list compact" style={{ marginTop: 16 }}>
            <div><span><CarFront /> Camera</span><b>Android DroidCam</b></div>
            <div><span><Radio /> Detection model</span><b>YOLO11n</b></div>
            <div><span><Activity /> Confidence threshold</span><b>35%</b></div>
          </div>
        </div>
      </div>

      <div className="panel" style={{ marginTop: 20 }}>
        <div className="panel-head">
          <div>
            <h3>Distance estimation</h3>
            <p>Experimental monocular known-width method</p>
          </div>
          <Status tone="amber">
            {roadStatus.calibration_status === "CALIBRATED"
              ? "CALIBRATION LOADED · VALIDATION PENDING"
              : "CALIBRATION PENDING"}
          </Status>
        </div>
        <div className="config-grid">
          <div>
            <span>Camera calibration</span>
            <b>
              {roadStatus.calibration_status === "CALIBRATED"
                ? "Loaded (preliminary)"
                : "Pending"}
            </b>
          </div>
          <div><span>Measurement method</span><b>Monocular known-width</b></div>
          <div>
            <span>Current numeric estimates</span>
            <b>
              {roadStatus.detected_objects?.filter(item =>
                typeof item.estimated_distance_meters === "number"
              ).length ?? 0}
            </b>
          </div>
          <div>
            <span>Measurement status</span>
            <b>
              {roadStatus.calibration_status === "CALIBRATED"
                ? "Experimental · validation pending"
                : "Not calibrated"}
            </b>
          </div>
        </div>
        <div className="note-box warning" style={{ marginTop: 14 }}>
          {roadStatus.calibration_status === "CALIBRATED"
            ? "Calibration parameters are loaded. Numeric distance estimates are preliminary and have not been validated against measured real-world distances. Do not use them for collision warnings, braking decisions, or other driving actions."
            : "Distance estimates are not available until calibration parameters are loaded. After loading, estimates remain experimental until validated against measured real-world distances. Do not use them for collision warnings, braking decisions, or other driving actions."}
        </div>
      </div>

      <div className="panel" style={{ marginTop: 20 }}>
        <div className="panel-head">
          <div>
            <h3>Supported road objects</h3>
            <p>Object classes currently enabled in the detector</p>
          </div>
        </div>
        <div className="mini-stats">
          {["Person", "Car", "Motorcycle", "Bus", "Truck", "Bicycle", "Traffic light", "Stop sign"].map(name => (
            <div key={name}>
              <span>YOLO class</span>
              <b>{name}</b>
              <small>Detection enabled</small>
            </div>
          ))}
        </div>
      </div>
    </>
  );
}
function Emergency(){return <><SectionTitle eyebrow="RESPONSE / INCIDENT MANAGEMENT" title="Emergency center" desc="Review incidents, emergency contacts and notification readiness." action={<button className="btn danger"><Siren size={15}/> Test alert</button>}/><div className="system-banner amber-banner"><div className="banner-icon amber-icon"><AlertTriangle size={22}/></div><div><b>No active emergency</b><p>Emergency actions are in demo mode. No calls or messages will be sent.</p></div><Status tone="amber">STANDBY</Status></div><div className="content-grid"><div className="panel"><div className="panel-head"><div><h3>Incident timeline</h3><p>Vehicle safety event history</p></div></div><div className="timeline">{events.map((e,i)=><div className="timeline-item" key={i}><div className={'timeline-dot '+e.color}/><div><div className="timeline-top"><b>{e.type}</b><small>{e.time}</small></div><p>{e.detail}</p><span className={'event-level '+e.color}>{e.level}</span></div></div>)}</div></div><div className="panel"><div className="panel-head"><div><h3>Emergency readiness</h3><p>Prototype configuration</p></div></div><div className="check-list"><div><CheckCircle2/> GPS coordinates <b>Demo available</b></div><div><CheckCircle2/> Incident event log <b>Available</b></div><div><AlertTriangle/> Emergency contact <b className="warn-text">Not configured</b></div><div><AlertTriangle/> SMS / GSM module <b className="warn-text">Not connected</b></div><div><AlertTriangle/> Crash detection validation <b className="warn-text">Pending</b></div></div><div className="note-box">Before enabling real emergency notifications, verify incident detection and obtain consent for sharing location and contact details.</div></div></div></>}

function Analytics() {
  const [data, setData] = useState({
    sensors: [],
    drivers: [],
    warnings: [],
    alerts: []
  });
  const [loading, setLoading] = useState(true);
  const [lastUpdated, setLastUpdated] = useState(null);
  const [errors, setErrors] = useState([]);

  useEffect(() => {
    let active = true;

    const getRows = (result, keys) => {
      if (Array.isArray(result)) return result;
      for (const key of keys) {
        if (Array.isArray(result?.[key])) return result[key];
      }
      return [];
    };

    const loadAnalytics = async () => {
      const endpoints = [
        { key: "sensors", url: "/api/sensor/readings", fields: ["readings", "sensor_readings", "data"] },
        { key: "drivers", url: "/api/driver/readings", fields: ["readings", "driver_readings", "data"] },
        { key: "warnings", url: "/api/warnings", fields: ["warnings", "data"] },
        { key: "alerts", url: "/api/alerts", fields: ["alerts", "data"] }
      ];

      const results = await Promise.all(
        endpoints.map(async (endpoint) => {
          try {
            const response = await fetch(
              `http://127.0.0.1:5000${endpoint.url}?limit=100`
            );

            if (!response.ok) {
              throw new Error(`${endpoint.url}: HTTP ${response.status}`);
            }

            const result = await response.json();

            if (result.success === false) {
              throw new Error(result.error || "API request failed");
            }

            return {
              key: endpoint.key,
              rows: getRows(result, endpoint.fields),
              error: null
            };
          } catch (error) {
            return {
              key: endpoint.key,
              rows: [],
              error: error.message
            };
          }
        })
      );

      if (!active) return;

      const nextData = {
        sensors: [],
        drivers: [],
        warnings: [],
        alerts: []
      };

      const nextErrors = [];

      results.forEach((result) => {
        nextData[result.key] = result.rows;
        if (result.error) nextErrors.push(result.error);
      });

      setData(nextData);
      setErrors(nextErrors);
      setLastUpdated(new Date());
      setLoading(false);
    };

    loadAnalytics();
    const timer = setInterval(loadAnalytics, 10000);

    return () => {
      active = false;
      clearInterval(timer);
    };
  }, []);

  const getDate = (item) =>
    item.recorded_at || item.created_at || item.timestamp || "";

  const getSensorValue = (item) =>
    Number(
      item.sensor_value ??
      item.reading ??
      item.value ??
      item.mq3_value ??
      item.alcohol_reading ??
      0
    );

  const getDriverStatus = (item) =>
    String(item.driver_status || item.status || "UNKNOWN").toUpperCase();

  const attentiveCount = data.drivers.filter((item) =>
    getDriverStatus(item).includes("ATTENTIVE")
  ).length;

  const drowsyCount = data.drivers.filter((item) =>
    getDriverStatus(item).includes("DROWSY")
  ).length;

  const distractedCount = data.drivers.filter((item) =>
    getDriverStatus(item).includes("DISTRACT")
  ).length;

  const sensorChart = [...data.sensors]
    .reverse()
    .map((item, index) => {
      const date = getDate(item);
      const parsedDate = date ? new Date(date) : null;

      return {
        name: parsedDate && !Number.isNaN(parsedDate.getTime())
          ? parsedDate.toLocaleTimeString([], {
              hour: "2-digit",
              minute: "2-digit"
            })
          : `Reading ${index + 1}`,
        value: getSensorValue(item)
      };
    });

  const recentEvents = [
    ...data.alerts.map((item) => ({
      id: `alert-${item.id}`,
      type: item.alert_type || "Alert",
      message: item.alert_message || "Alert recorded",
      severity: item.severity || "UNKNOWN",
      source: item.source || "SYSTEM",
      date: getDate(item),
      category: "ALERT"
    })),
    ...data.warnings.map((item) => ({
      id: `warning-${item.id}`,
      type: item.warning_type || "Warning",
      message: item.warning_message || "Warning recorded",
      severity: item.severity || "UNKNOWN",
      source: item.source || "SYSTEM",
      date: getDate(item),
      category: "WARNING"
    }))
  ]
    .sort((a, b) => new Date(b.date || 0) - new Date(a.date || 0))
    .slice(0, 8);

  const formatTime = (value) => {
    if (!value) return "Time unavailable";
    const date = new Date(value);
    return Number.isNaN(date.getTime())
      ? value
      : date.toLocaleString();
  };

  return (
    <>
      <SectionTitle
        eyebrow="INSIGHTS / ANALYTICS"
        title="Driving analytics"
        desc="Database-backed driver monitoring, sensor readings and safety events."
        action={
          <button
            className="btn secondary"
            onClick={() => window.location.reload()}
          >
            <RefreshCw size={15} /> Refresh dashboard
          </button>
        }
      />

      <div className="system-banner">
        <div className="banner-icon">
          <Activity size={22} />
        </div>
        <div>
          <b>Analytics data connection</b>
          <p>
            {loading
              ? "Loading records from the Flask database..."
              : errors.length === 0
              ? "All four analytics data sources responded successfully."
              : `${4 - errors.length} of 4 data sources connected. Check unavailable APIs below.`}
          </p>
        </div>
        <Status tone={loading ? "amber" : errors.length ? "amber" : "green"}>
          {loading ? "LOADING" : errors.length ? "PARTIAL DATA" : "CONNECTED"}
        </Status>
      </div>

      {errors.length > 0 && (
        <div className="note-box warning analytics-error">
          <AlertTriangle size={17} />
          <div>
            <b>Some analytics data could not be loaded:</b>
            {errors.map((error, index) => (
              <p key={index}>{error}</p>
            ))}
          </div>
        </div>
      )}

      <div className="analytics-updated muted">
        Last updated: {lastUpdated ? lastUpdated.toLocaleTimeString() : "Waiting..."}
        <span> · Automatically refreshes every 10 seconds</span>
      </div>

      <div className="metrics-grid">
        <Metric
          label="Sensor readings"
          value={data.sensors.length}
          icon={Wind}
          tone="blue"
          foot="Stored sensor records"
        />
        <Metric
          label="Driver records"
          value={data.drivers.length}
          icon={Eye}
          tone="purple"
          foot="Stored camera readings"
        />
        <Metric
          label="Warnings"
          value={data.warnings.length}
          icon={AlertTriangle}
          tone="amber"
          foot="Warning history records"
        />
        <Metric
          label="Alerts"
          value={data.alerts.length}
          icon={Siren}
          tone="red"
          foot="Alert history records"
        />
      </div>

      <div className="metrics-grid analytics-secondary-metrics">
        <Metric
          label="Attentive records"
          value={attentiveCount}
          icon={CheckCircle2}
          tone="green"
          foot="Driver status records"
        />
        <Metric
          label="Drowsy records"
          value={drowsyCount}
          icon={AlertTriangle}
          tone="amber"
          foot="Driver status records"
        />
        <Metric
          label="Distracted records"
          value={distractedCount}
          icon={Eye}
          tone="purple"
          foot="Driver status records"
        />
        <Metric
          label="Total safety events"
          value={data.warnings.length + data.alerts.length}
          icon={Activity}
          tone="blue"
          foot="Warnings plus alerts"
        />
      </div>

      <div className="content-grid">
        <div className="panel">
          <div className="panel-head">
            <div>
              <h3>Sensor reading trend</h3>
              <p>Latest stored sensor records · MQ-3 simulation scale</p>
            </div>
            <Status tone="blue">DATABASE</Status>
          </div>

          <div className="chart tall">
            {sensorChart.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={sensorChart}>
                  <defs>
                    <linearGradient id="analyticsSensorFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#35B9FF" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#35B9FF" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid stroke="#23354a" strokeDasharray="3 5" vertical={false} />
                  <XAxis dataKey="name" stroke="#75869a" tickLine={false} axisLine={false} />
                  <YAxis stroke="#75869a" tickLine={false} axisLine={false} />
                  <Tooltip
                    contentStyle={{
                      background: "#101e30",
                      border: "1px solid #29405b",
                      borderRadius: 8,
                      color: "#fff"
                    }}
                  />
                  <Area
                    type="monotone"
                    dataKey="value"
                    name="Sensor reading"
                    stroke="#35B9FF"
                    strokeWidth={2}
                    fill="url(#analyticsSensorFill)"
                  />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="analytics-empty">
                {loading ? "Loading sensor readings..." : "No sensor records available."}
              </div>
            )}
          </div>
        </div>

        <div className="panel">
          <div className="panel-head">
            <div>
              <h3>Driver status distribution</h3>
              <p>Stored driver monitoring records</p>
            </div>
          </div>

          <div className="analytics-status-list">
            {[
              { label: "Attentive", value: attentiveCount, tone: "green" },
              { label: "Drowsy", value: drowsyCount, tone: "amber" },
              { label: "Distracted", value: distractedCount, tone: "purple" }
            ].map((item) => {
              const total = data.drivers.length;
              const percent = total
                ? Math.round((item.value / total) * 100)
                : 0;

              return (
                <div className="analytics-status-item" key={item.label}>
                  <div>
                    <span>{item.label}</span>
                    <b>{item.value} ({percent}%)</b>
                  </div>
                  <div className="progress">
                    <i
                      className={item.tone}
                      style={{ width: `${percent}%` }}
                    />
                  </div>
                </div>
              );
            })}

            {!loading && data.drivers.length === 0 && (
              <div className="analytics-empty">
                No driver records available.
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="panel analytics-events-panel">
        <div className="panel-head">
          <div>
            <h3>Recent warnings and alerts</h3>
            <p>Latest records from the warning and alert history tables</p>
          </div>
          <Status tone="blue">{recentEvents.length} RECORDS</Status>
        </div>

        {recentEvents.length > 0 ? (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>TYPE</th>
                  <th>MESSAGE</th>
                  <th>SEVERITY</th>
                  <th>SOURCE</th>
                  <th>RECORDED AT</th>
                </tr>
              </thead>
              <tbody>
                {recentEvents.map((event) => (
                  <tr key={event.id}>
                    <td>
                      <span className="analytics-event-type">
                        {event.category}
                      </span>
                      <br />
                      {event.type}
                    </td>
                    <td>{event.message}</td>
                    <td>
                      <Status
                        tone={
                          event.severity.toUpperCase() === "HIGH" ||
                          event.severity.toUpperCase() === "CRITICAL"
                            ? "red"
                            : event.severity.toUpperCase() === "MEDIUM"
                            ? "amber"
                            : "green"
                        }
                      >
                        {event.severity}
                      </Status>
                    </td>
                    <td>{event.source}</td>
                    <td>{formatTime(event.date)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="analytics-empty">
            {loading
              ? "Loading safety events..."
              : "No warning or alert records available."}
          </div>
        )}
      </div>

      <div className="note-box analytics-disclaimer">
        Analytics reflect the records returned by the backend APIs, limited to
        the latest 100 records per source. MQ-3 readings are simulated until
        physical sensor hardware is connected. Driver status counts represent
        stored records, not unique drivers or a certified safety assessment.
      </div>
    </>
  );
}
function Login({onLogin}){const [email,setEmail]=useState('operator@sentra.local');const [pass,setPass]=useState('sentra-demo');return <div className="login-screen"><div className="login-left"><Brand/><div className="login-hero"><div className="eyebrow">INTELLIGENT VEHICLE SAFETY</div><h1>Every journey.<br/><span>More aware.</span></h1><p>A unified driver monitoring and road safety console for the next generation of connected mobility.</p><div className="login-features"><span><ShieldCheck/> Driver awareness</span><span><Activity/> Real-time telemetry</span><span><Radio/> Connected safety</span></div></div><div className="login-foot">SENTRA ROVER · CAPSTONE PROTOTYPE 2026–27</div></div><div className="login-right"><div className="login-card"><div className="login-symbol"><LockKeyhole size={22}/></div><h2>Welcome back</h2><p>Sign in to access your safety dashboard.</p><label>Email address</label><div className="input-wrap"><Mail size={16}/><input value={email} onChange={e=>setEmail(e.target.value)} type="email"/></div><label>Password</label><div className="input-wrap"><KeyRound size={16}/><input value={pass} onChange={e=>setPass(e.target.value)} type="password"/></div><button className="btn primary login-btn" onClick={onLogin}>Sign in <ArrowUpRight size={16}/></button><div className="demo-credentials">DEMO ACCESS · Any non-empty email and password</div><div className="login-disclaimer">Prototype interface only. Authentication is simulated in this frontend and is not secure for production use.</div></div></div></div>}

function DistanceValidation() {
  const [metrics, setMetrics] = useState(null);
  const [samples, setSamples] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [actual, setActual] = useState("");
  const [estimated, setEstimated] = useState("");
  const [objectClass, setObjectClass] = useState("person");
  const [notes, setNotes] = useState("");

  const loadData = async () => {
    try {
      const [metricsResponse, samplesResponse] = await Promise.all([
        fetch("http://127.0.0.1:5000/api/distance-validation/metrics"),
        fetch("http://127.0.0.1:5000/api/distance-validation/samples")
      ]);

      if (!metricsResponse.ok || !samplesResponse.ok) {
        throw new Error("Could not load validation data.");
      }

      const metricsData = await metricsResponse.json();
      const samplesData = await samplesResponse.json();

      setMetrics(metricsData);
      setSamples(samplesData.samples || []);
      setError("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleSubmit = async (event) => {
    event.preventDefault();

    try {
      const response = await fetch(
        "http://127.0.0.1:5000/api/distance-validation/add",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            actual_distance_m: actual,
            estimated_distance_m: estimated,
            object_class: objectClass,
            notes
          })
        }
      );

      const result = await response.json();

      if (!response.ok || !result.success) {
        throw new Error(result.message || "Could not save sample.");
      }

      setActual("");
      setEstimated("");
      setNotes("");
      await loadData();

      alert("Validation sample saved successfully!");
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) {
    return <div className="panel">Loading distance validation data...</div>;
  }

  return (
    <div>
      <div className="page-heading">
        <h1>DISTANCE VALIDATION</h1>
        <p>Compare camera estimates against manually measured distances.</p>
      </div>

      {error && <div className="note-box warning">{error}</div>}

      <div className="config-grid">
        <div className="panel">
          <span>Total samples</span>
          <h2>{metrics?.sample_count ?? 0}</h2>
        </div>
        <div className="panel">
          <span>Mean Absolute Error</span>
          <h2>{metrics?.mean_absolute_error_m ?? "—"} m</h2>
        </div>
        <div className="panel">
          <span>RMSE</span>
          <h2>{metrics?.root_mean_squared_error_m ?? "—"} m</h2>
        </div>
        <div className="panel">
          <span>Mean Percentage Error</span>
          <h2>
            {metrics?.mean_absolute_percentage_error ?? "—"}%
          </h2>
        </div>
      </div>

      <div className="panel" style={{ marginTop: 20 }}>
        <div className="panel-head">
          <div>
            <h3>Record a measurement</h3>
            <p>Enter a manually measured distance and its camera estimate.</p>
          </div>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="config-grid">
            <label>
              Actual distance (metres)
              <input
                type="number"
                min="0.01"
                step="0.01"
                required
                value={actual}
                onChange={(e) => setActual(e.target.value)}
              />
            </label>

            <label>
              Estimated distance (metres)
              <input
                type="number"
                min="0.01"
                step="0.01"
                required
                value={estimated}
                onChange={(e) => setEstimated(e.target.value)}
              />
            </label>

            <label>
              Object class
              <select
                value={objectClass}
                onChange={(e) => setObjectClass(e.target.value)}
              >
                <option value="person">Person</option>
                <option value="car">Car</option>
                <option value="motorcycle">Motorcycle</option>
                <option value="bus">Bus</option>
                <option value="truck">Truck</option>
                <option value="bicycle">Bicycle</option>
              </select>
            </label>

            <label>
              Notes
              <input
                type="text"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Measurement conditions"
              />
            </label>
          </div>

          <button type="submit" style={{ marginTop: 16 }}>
            Save measurement
          </button>
        </form>
      </div>

      <div className="panel" style={{ marginTop: 20 }}>
        <div className="panel-head">
          <div>
            <h3>Recorded measurements</h3>
            <p>Saved distance comparison samples.</p>
          </div>
        </div>

        <div style={{ overflowX: "auto" }}>
          <table>
            <thead>
              <tr>
                <th>Object</th>
                <th>Actual (m)</th>
                <th>Estimated (m)</th>
                <th>Error (m)</th>
                <th>Error (%)</th>
                <th>Notes</th>
              </tr>
            </thead>
            <tbody>
              {samples.map((sample, index) => (
                <tr key={index}>
                  <td>{sample.object_class}</td>
                  <td>{sample.actual_distance_m}</td>
                  <td>{sample.estimated_distance_m}</td>
                  <td>{sample.absolute_error_m}</td>
                  <td>{sample.percentage_error}%</td>
                  <td>{sample.notes}</td>
                </tr>
              ))}

              {samples.length === 0 && (
                <tr>
                  <td colSpan="6">No measurements recorded yet.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div className="note-box warning" style={{ marginTop: 16 }}>
        These metrics describe recorded samples only. Real-world accuracy
        must be validated using independently measured distances. Do not
        use experimental estimates for driving or collision decisions.
      </div>
    </div>
  );
}

export default function App(){
const [telemetry, setTelemetry] = useState(null);
const [cameraStatus, setCameraStatus] = useState(null);
const [apiError, setApiError] = useState(false);

useEffect(() => {
  let active = true;
  const loadTelemetry = async () => {
    try {
      const response = await fetch("http://127.0.0.1:5000/api/telemetry");
      if (!response.ok) throw new Error("Flask telemetry API unavailable");
      const data = await response.json();
      if (active) {
        setTelemetry(data);
        setApiError(false);
      }
    } catch (error) {
      if (active) setApiError(true);
    }
  };
  const loadCameraStatus = async () => {
    try {
      const response = await fetch("http://127.0.0.1:5000/api/camera/status");
      if (!response.ok) throw new Error("Camera status API unavailable");
      const data = await response.json();
      if (active) setCameraStatus(data);
    } catch (error) {
      if (active) setCameraStatus(null);
    }
  };
  loadTelemetry();
  loadCameraStatus();
  const telemetryTimer = setInterval(loadTelemetry, 1000);
  const cameraTimer = setInterval(loadCameraStatus, 1000);
  return () => {
    active = false;
    clearInterval(telemetryTimer);
    clearInterval(cameraTimer);
  };
}, []);
const [logged,setLogged]=useState(false);const [page,setPage]=useState('overview');const [sidebar,setSidebar]=useState(false);const [query,setQuery]=useState('');const [notice,setNotice]=useState(false);const current=nav.find(n=>n.id===page)||nav[0];const PageIcon=current.icon;const content = useMemo(() => {
  switch (page) {
    case 'driver':
      return <Driver telemetry={telemetry} cameraStatus={cameraStatus} apiError={apiError} />;
    case 'alcohol':
      return <Alcohol telemetry={telemetry} apiError={apiError} />;
    case 'road':
      return <Road />;
    case 'emergency':
      return <Emergency />;
    case 'analytics':
      return <Analytics />;
    case 'validation':
      return <DistanceValidation />;
    default:
      return <Overview setPage={setPage} />;
  }
}, [page, telemetry, cameraStatus, apiError]);if(!logged)return <Login onLogin={()=>setLogged(true)}/>;return <div className="app-shell"><aside className={'sidebar '+(sidebar?'show':'')}><Brand/><div className="workspace-switch"><div className="workspace-avatar">SR</div><div><b>Sentra Rover Lab</b><small>Prototype workspace</small></div><ChevronDown size={15}/></div><div className="nav-label">WORKSPACE</div>{nav.filter(n=>n.group==='WORKSPACE').map(n=><button key={n.id} className={'nav-item '+(page===n.id?'active':'')} onClick={()=>{setPage(n.id);setSidebar(false)}}><n.icon size={18}/>{n.label}{n.id==='emergency'&&<span className="nav-count">3</span>}</button>)}<div className="nav-label insights-label">INSIGHTS</div>{nav.filter(n=>n.group==='INSIGHTS').map(n=><button key={n.id} className={'nav-item '+(page===n.id?'active':'')} onClick={()=>{setPage(n.id);setSidebar(false)}}><n.icon size={18}/>{n.label}</button>)}<div className="sidebar-bottom"><div className="help-card"><CircleHelp size={17}/><b>Need help?</b><p>Review the prototype setup and sensor connection status.</p><button onClick={()=>setPage('analytics')}>View system insights <ArrowUpRight size={13}/></button></div><button className="nav-item" onClick={()=>setLogged(false)}><LogOut size={17}/> Sign out</button><div className="user-row"><div className="user-avatar">OP</div><div><b>Operator</b><small>Administrator</small></div><Settings size={16}/></div></div></aside><main className="main-area"><header className="topbar"><div className="top-left"><button className="mobile-menu icon-btn" onClick={()=>setSidebar(!sidebar)}><Menu/></button><div className="breadcrumb">Workspace <span>/</span> <b>{current.label}</b></div></div><div className="top-actions"><div className="connection"><span className="live-dot"/> DEMO SYSTEM ONLINE</div><button className="icon-btn notification-btn" onClick={()=>setNotice(!notice)}><Bell size={18}/><i/></button><div className="top-user"><div className="user-avatar">OP</div><span>Operator</span><ChevronDown size={14}/></div></div>{notice&&<div className="notification-pop"><b>Notifications</b><p>No new critical alerts.</p><small>Demo notification center</small></div>}</header><div className="page-content">{content}<footer><span>© 2026 SENTRA ROVER · Smart Driver Safety Platform</span><span><span className="live-dot"/> Prototype · Demo data only</span></footer></div></main></div>}



