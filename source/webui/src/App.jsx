import { useEffect, useRef, useState } from 'react'
import {
  CircleUserRound,
  FileUp,
  Cpu,
  Logs,
  Mouse,
  Palette,
  Plus,
  Settings2,
  Smartphone,
  TerminalSquare,
  Trash2,
  UserRoundPlus,
  Zap,
  Grid2x2,
  Target,
  CircleCheck,
  LockKeyhole,
} from 'lucide-react'
import { api } from './api'

const pages = [
  { id: 'overview', label: 'Overview', icon: Grid2x2 },
  { id: 'general', label: 'General', icon: Settings2 },
  { id: 'aim', label: 'Aim', icon: Target },
  { id: 'trigger', label: 'Trigger', icon: Zap },
  { id: 'silent', label: 'Silentbot', icon: Target },
  { id: 'color', label: 'Color', icon: Palette },
  { id: 'mouse', label: 'Mouse', icon: Mouse },
  { id: 'system', label: 'System', icon: TerminalSquare },
  { id: 'mobile', label: 'Mobile', icon: Smartphone },
  { id: 'flasher', label: 'Flasher', icon: Cpu },
  { id: 'logs', label: 'Logs', icon: Logs },
  { id: 'profiles', label: 'Profiles', icon: UserRoundPlus },
]

const sectionFields = {
  general: {
    title: 'General Settings',
    subtitle: 'Core capture, target, status, and smoothing controls.',
    section: 'Settings',
    fields: [
      ['x-fov', 'Capture Width', 'Wider scan area sees more but costs more work.', 'number', 'px'],
      ['y-fov', 'Capture Height', 'Taller scan area sees more vertical space.', 'number', 'px'],
      ['valorant-sensitivity', 'Sensitivity', 'Keeps flick distance matched to in-game sensitivity.', 'number', 'x'],
      ['target-location', 'Target Location', 'Lower ratio aims higher inside the detected target.', 'number', 'ratio'],
      ['player-color', 'Color Preset', 'Outline color the detector searches for.', 'select', ['PURPLE', 'YELLOW', 'RED', 'ANTIASTRA', 'YELLOW1', 'YELLOW2', 'PURPLEV2', 'CUSTOM']],
      ['stream-proof', 'Notification Sounds', 'Play local beeps for status changes.', 'toggle'],
      ['status-toggle', 'Master Status Key', 'Turns runtime assistance on or off.', 'keybind'],
      ['change-color-key', 'Color Cycle Key', 'Switches between preset detector colors.', 'keybind'],
      ['notification-active-sound', 'Active Sound', 'Local audio file played when a feature turns on.', 'text', 'file'],
      ['notification-deactive-sound', 'Inactive Sound', 'Local audio file played when a feature turns off.', 'text', 'file'],
    ],
    secondary: {
      section: 'MOUSE',
      fields: [
        ['smoothing-mode', 'Smoothing Mode', 'Off is raw. V1 is steady. V2 resets after pauses.', 'select', ['off', 'v1', 'v2']],
        ['smoothing-filter-length', 'Smoothing Filter', 'Higher value is smoother but slower to respond.', 'number', 'samples'],
      ],
    },
  },
  aim: {
    title: 'Aim Settings',
    subtitle: 'Continuous target movement controls.',
    section: 'AIMBOT',
    fields: [
      ['enabled', 'Enabled', 'Allows normal aim movement.', 'toggle'],
      ['key-bind', 'Hold Key', 'Move toward target while this key is held.', 'keybind'],
      ['toggle-mode', 'Toggle Mode', 'Use an aim toggle instead of hold only.', 'toggle'],
      ['toggle-key', 'Toggle Key', 'Toggles aim movement when toggle mode is on.', 'keybind'],
      ['x-speed', 'Horizontal Speed', 'Higher value moves faster left and right.', 'number', 'x'],
      ['y-speed', 'Vertical Speed', 'Higher value moves faster up and down.', 'number', 'y'],
      ['x-only', 'Horizontal Only', 'Removes vertical aim movement.', 'toggle'],
      ['random-speed', 'Random Range', 'Vary speed inside the X and Y ranges.', 'toggle'],
      ['x-random', 'Horizontal Range', 'Min and max horizontal speed when random is on.', 'range'],
      ['y-random', 'Vertical Range', 'Min and max vertical speed when random is on.', 'range'],
    ],
  },
  trigger: {
    title: 'Trigger Settings',
    subtitle: 'Shot timing and target-window controls.',
    section: 'TRIGGERBOT',
    fields: [
      ['enabled', 'Enabled', 'Allows automatic click checks.', 'toggle'],
      ['key-bind', 'Hold Key', 'Check and click while this key is held.', 'keybind'],
      ['toggle-mode', 'Toggle Mode', 'Keep trigger checks active after toggling.', 'toggle'],
      ['trigger-toggle', 'Toggle Key', 'Turns trigger toggle mode on or off.', 'keybind'],
      ['x_threshold', 'X Threshold', 'Higher value accepts wider horizontal offset.', 'number', 'px'],
      ['y_threshold', 'Y Threshold', 'Higher value accepts wider vertical offset.', 'number', 'px'],
      ['delay-before-shoot', 'Delay Before', 'Wait before the click output.', 'number', 's'],
      ['delay-after-shoot', 'Delay After', 'Cooldown after each click output.', 'number', 's'],
    ],
  },
  silent: {
    title: 'Silentbot Settings',
    subtitle: 'Direct flick and return movement controls.',
    section: 'SILENTBOT',
    fields: [
      ['enabled', 'Enabled', 'Allows direct flick output.', 'toggle'],
      ['key-bind', 'Flick Key', 'Flicks toward target while this key is held.', 'keybind'],
      ['only-flick', 'Only Flick', 'Stay on target instead of returning after click.', 'toggle'],
      ['x-fov', 'Flick Width', 'Horizontal target window used only by Silentbot.', 'number', 'px'],
      ['y-fov', 'Flick Height', 'Vertical target window used only by Silentbot.', 'number', 'px'],
    ],
  },
  color: {
    title: 'Color Tuning',
    subtitle: 'Custom detector color range controls.',
    section: 'CC',
    fields: [
      ['lower', 'HSV Lower', 'Lower H, S, and V limit for custom color.', 'hsv'],
      ['upper', 'HSV Upper', 'Upper H, S, and V limit for custom color.', 'hsv'],
      ['change-color-key', 'Color Input Key', 'Key used by the custom color input flow.', 'keybind'],
    ],
  },
  mouse: {
    title: 'Mouse Output',
    subtitle: 'Hardware movement output and recoil controls.',
    section: 'RCS',
    fields: [
      ['enabled', 'RCS', 'Adds a small downward move while firing.', 'toggle'],
    ],
  },
  system: {
    title: 'System Settings',
    subtitle: 'Console visibility and shutdown controls.',
    section: 'Settings',
    fields: [
      ['show-console', 'Show Console Key', 'Shows the local console window.', 'keybind'],
      ['hide-console', 'Hide Console Key', 'Hides the local console window.', 'keybind'],
      ['destroy-key', 'Shutdown Key', 'Closes the full app from a hotkey.', 'keybind'],
    ],
  },
}

const keyboardKeybinds = {
  Backspace: 'backspace',
  Tab: 'tab',
  Clear: 'clear',
  Enter: 'enter',
  Control: 'ctrl',
  Alt: 'alt',
  Pause: 'pause',
  CapsLock: 'capslock',
  ' ': 'space',
  Spacebar: 'space',
  PageUp: 'page up',
  PageDown: 'page down',
  End: 'end',
  Home: 'home',
  ArrowLeft: 'left arrow',
  ArrowUp: 'up arrow',
  ArrowRight: 'right arrow',
  ArrowDown: 'down arrow',
  PrintScreen: 'print screen',
  Insert: 'insert',
  Delete: 'delete',
  NumLock: 'numlock',
  ScrollLock: 'scrolllock',
  BrowserBack: 'browser back',
  BrowserForward: 'browser forward',
  BrowserRefresh: 'browser refresh',
  BrowserStop: 'browser stop',
  BrowserSearch: 'browser search',
  BrowserFavorites: 'browser favorites',
  BrowserHome: 'browser home',
  AudioVolumeMute: 'volume mute',
  AudioVolumeDown: 'volume down',
  AudioVolumeUp: 'volume up',
  MediaTrackNext: 'media next',
  MediaTrackPrevious: 'media prev',
  MediaStop: 'media stop',
  MediaPlayPause: 'media play',
}

const codedKeybinds = {
  ShiftLeft: 'left shift',
  ShiftRight: 'right shift',
  ControlLeft: 'left ctrl',
  ControlRight: 'right ctrl',
  AltLeft: 'left alt',
  AltRight: 'right alt',
}

const authStorage = {
  mode: 'scaredx.auth.mode',
  username: 'scaredx.auth.username',
  autoDevice: 'scaredx.auth.autoDevice',
}

export function App() {
  const [page, setPage] = useState(() => {
    const candidate = window.location.hash.replace('#', '')
    return pages.some((item) => item.id === candidate) ? candidate : 'overview'
  })
  const [config, setConfig] = useState({})
  const [status, setStatus] = useState({})
  const [logs, setLogs] = useState([])
  const [profiles, setProfiles] = useState([])
  const [flasher, setFlasher] = useState(null)
  const [flasherPorts, setFlasherPorts] = useState([])
  const [mobileAccess, setMobileAccess] = useState(null)
  const [toast, setToast] = useState(null)
  const [saving, setSaving] = useState(false)
  const [auth, setAuth] = useState(null)
  const [bridge, setBridge] = useState({
    state: api.bridge.remote ? 'connecting' : 'local',
    detail: api.bridge.remote ? 'Connecting to the local controller.' : 'Packaged local controller UI.',
  })
  const pending = useRef({})
  const debounce = useRef(null)

  useEffect(() => {
    api.authStatus().then((result) => {
      setAuth(result)
      markBridgeConnected()
    }).catch((error) => markBridgeFailure(error, true))
  }, [])

  useEffect(() => {
    if (auth?.auth !== 'ready') return undefined
    if (window.location.pathname === '/login') {
      window.history.replaceState(null, '', '/')
    }
    api.config().then((result) => {
      setConfig(result)
      markBridgeConnected()
    }).catch((error) => markBridgeFailure(error, true))
    refreshStatus()
    return undefined
  }, [auth?.auth])

  useEffect(() => {
    if (auth?.auth === 'ready') return undefined
    if (window.location.pathname !== '/login') {
      window.history.replaceState(null, '', '/login')
    }
    return undefined
  }, [auth?.auth])

  useEffect(() => {
    if (auth?.auth !== 'ready') return undefined
    const refreshVisibleStatus = () => {
      if (document.visibilityState === 'visible') refreshStatus()
    }
    const timer = setInterval(() => {
      refreshVisibleStatus()
    }, 10000)
    document.addEventListener('visibilitychange', refreshVisibleStatus)
    return () => {
      clearInterval(timer)
      document.removeEventListener('visibilitychange', refreshVisibleStatus)
    }
  }, [auth?.auth])

  useEffect(() => {
    if (auth?.auth !== 'ready') return
    if (page === 'profiles') refreshProfiles()
    if (page === 'logs') refreshLogs()
    if (page === 'mobile') refreshMobileAccess()
    if (page === 'flasher') {
      refreshFlasher()
      refreshFlasherPorts()
    }
  }, [auth?.auth, page])

  useEffect(() => {
    if (auth?.auth !== 'ready') return undefined
    const activeJob = flasher && ['preparing', 'downloading', 'flashing'].includes(flasher.job)
    if (page !== 'flasher' && !activeJob) return undefined
    const timer = setInterval(refreshFlasher, activeJob ? 1000 : 5000)
    return () => clearInterval(timer)
  }, [auth?.auth, page, flasher?.job])

  const navigate = (nextPage) => {
    window.location.hash = nextPage
    setPage(nextPage)
  }

  const notify = (message, kind = 'ok') => {
    setToast({ message, kind })
    window.clearTimeout(notify.timer)
    notify.timer = window.setTimeout(() => setToast(null), 2500)
  }

  const markBridgeConnected = () => {
    if (api.bridge.remote) setBridge({ state: 'connected', detail: 'Connected to the local controller.' })
  }

  const markBridgeFailure = (error, toastFailure = false) => {
    if (toastFailure) notify(error.message, 'error')
    if (!api.bridge.remote) return
    setBridge({
      state: 'unavailable',
      detail: error.message.includes('origin')
        ? 'This browser origin is not allowlisted by the local controller.'
        : 'Local controller unavailable. Start the software, allow this Vercel origin, and allow browser loopback access.',
    })
  }

  const refreshStatus = () => api.status().then((result) => {
    setStatus(result)
    setAuth(result)
    markBridgeConnected()
  }).catch(markBridgeFailure)
  const refreshLogs = () => api.logs().then((result) => {
    setLogs(result.entries || [])
    markBridgeConnected()
  }).catch(markBridgeFailure)
  const refreshProfiles = () => api.profiles().then((result) => {
    setProfiles(result.profiles || [])
    markBridgeConnected()
  }).catch(markBridgeFailure)
  const refreshFlasher = () => api.flasherStatus().then((result) => {
    setFlasher(result)
    markBridgeConnected()
  }).catch(markBridgeFailure)
  const refreshFlasherPorts = () => api.flasherPorts().then((result) => {
    setFlasherPorts(result.ports || [])
    markBridgeConnected()
  }).catch((error) => {
    setFlasherPorts([])
    markBridgeFailure(error)
  })
  const refreshMobileAccess = () => api.mobileAccess().then((result) => {
    setMobileAccess(result)
    markBridgeConnected()
  }).catch(markBridgeFailure)

  const queuePatch = (section, key, value) => {
    setConfig((current) => ({ ...current, [section]: { ...(current[section] || {}), [key]: value } }))
    pending.current[section] = { ...(pending.current[section] || {}), [key]: value }
    setSaving(true)
    window.clearTimeout(debounce.current)
    debounce.current = window.setTimeout(async () => {
      const patch = pending.current
      pending.current = {}
      try {
        const result = await api.patchConfig(patch)
        setConfig(result.config)
        notify('Saved', 'ok')
        refreshStatus()
      } catch (error) {
        notify(error.message, 'error')
        api.config().then(setConfig)
      } finally {
        setSaving(false)
      }
    }, 800)
  }

  const saveNow = async () => {
    if (!Object.keys(pending.current).length) return notify('Saved', 'ok')
    window.clearTimeout(debounce.current)
    const patch = pending.current
    pending.current = {}
    setSaving(true)
    try {
      const result = await api.patchConfig(patch)
      setConfig(result.config)
      notify('Saved', 'ok')
      refreshStatus()
    } catch (error) {
      notify(error.message, 'error')
    } finally {
      setSaving(false)
    }
  }

  const submitLogin = async (payload) => {
    const result = await api.login(payload)
    setAuth(result.status)
    setStatus(result.status)
    return result
  }

  if (!auth) {
    return (
      <div className="auth-shell">
        <div className="auth-panel loading"><LockKeyhole /><span>AUTHORIZATION</span></div>
      </div>
    )
  }

  if (auth.auth !== 'ready') {
    return (
      <>
        <LoginPage
          auth={auth}
          bridge={bridge}
          submitLogin={submitLogin}
          notify={notify}
          markBridgeFailure={markBridgeFailure}
        />
        {toast && <Toast {...toast} />}
      </>
    )
  }

  return (
    <div className="app-shell">
      <Topbar saveNow={saveNow} saving={saving} />
      <Sidebar page={page} setPage={navigate} />
      <main className={`workspace ${page === 'profiles' ? 'profiles-workspace' : ''}`}>
        <BridgeNotice bridge={bridge} />
        {page === 'overview' && <Overview status={status} refreshStatus={refreshStatus} notify={notify} />}
        {sectionFields[page] && (
          <SettingsPage spec={sectionFields[page]} config={config} queuePatch={queuePatch} notify={notify} />
        )}
        {page === 'flasher' && (
          <FlasherPage
            flasher={flasher}
            ports={flasherPorts}
            refreshFlasher={refreshFlasher}
            refreshPorts={refreshFlasherPorts}
            notify={notify}
          />
        )}
        {page === 'logs' && <LogPage logs={logs} refreshLogs={refreshLogs} />}
        {page === 'mobile' && <MobileAccessPage access={mobileAccess} refreshAccess={refreshMobileAccess} />}
        {page === 'profiles' && (
          <ProfilesPage
            profiles={profiles}
            refreshProfiles={refreshProfiles}
            refreshStatus={refreshStatus}
            setConfig={setConfig}
            notify={notify}
          />
        )}
      </main>
      {toast && <Toast {...toast} />}
    </div>
  )
}

function LoginPage({ auth, bridge, submitLogin, notify, markBridgeFailure }) {
  const [mode, setMode] = useState(() => localStorage.getItem(authStorage.mode) || 'device')
  const [username, setUsername] = useState(() => localStorage.getItem(authStorage.username) || '')
  const [password, setPassword] = useState('')
  const [pending, setPending] = useState(false)
  const [error, setError] = useState(auth.auth_error || '')
  const autoDeviceAttempted = useRef(false)

  const login = async (nextMode = mode, automatic = false) => {
    if (pending) return
    setPending(true)
    setError('')
    try {
      const payload = nextMode === 'device'
        ? { mode: 'device' }
        : { mode: 'user', username: username.trim(), password }
      const result = await submitLogin(payload)
      localStorage.setItem(authStorage.mode, nextMode)
      if (nextMode === 'device') {
        localStorage.setItem(authStorage.autoDevice, 'yes')
      } else {
        localStorage.setItem(authStorage.username, username.trim())
      }
      window.history.replaceState(null, '', '/')
      notify(result.message || 'Authenticated.')
    } catch (requestError) {
      setError(requestError.message)
      if (!automatic) notify(requestError.message, 'error')
      if (/fetch|network/i.test(requestError.message)) markBridgeFailure(requestError)
    } finally {
      setPending(false)
      setPassword('')
    }
  }

  useEffect(() => {
    const shouldAutoDevice = mode === 'device'
      && localStorage.getItem(authStorage.autoDevice) === 'yes'
      && !autoDeviceAttempted.current
    if (!shouldAutoDevice) return
    autoDeviceAttempted.current = true
    login('device', true)
  }, [])

  const chooseMode = (nextMode) => {
    setMode(nextMode)
    localStorage.setItem(authStorage.mode, nextMode)
    setError('')
  }

  return (
    <main className="auth-shell">
      <section className="auth-panel">
        <div className="auth-kicker"><LockKeyhole /> AUTHORIZATION</div>
        <h1>SCAREDX ACCESS</h1>
        <p>Select a login method to unlock the local controller.</p>
        <div className="auth-tabs">
          <button className={mode === 'device' ? 'active' : ''} onClick={() => chooseMode('device')} disabled={pending}>
            Device Login
          </button>
          <button className={mode === 'user' ? 'active' : ''} onClick={() => chooseMode('user')} disabled={pending}>
            User Login
          </button>
        </div>
        {mode === 'user' && (
          <div className="auth-fields">
            <input
              autoComplete="username"
              placeholder="Username"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
              disabled={pending}
            />
            <input
              autoComplete="current-password"
              placeholder="Password"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              disabled={pending}
              onKeyDown={(event) => {
                if (event.key === 'Enter') login('user')
              }}
            />
          </div>
        )}
        <button className="auth-submit" onClick={() => login(mode)} disabled={pending || (mode === 'user' && (!username.trim() || !password))}>
          {pending ? 'AUTHORIZING' : 'LOGIN'}
        </button>
        <div className="auth-status">
          <span>State</span><strong>{upperStatus(pending ? 'pending' : auth.auth)}</strong>
        </div>
        {error && <div className="auth-error">{error}</div>}
        <BridgeNotice bridge={bridge} />
      </section>
    </main>
  )
}

function Topbar({ saveNow, saving }) {
  return (
    <header className="topbar">
      <div className="topbar-brand">SCAREDX <span>V1.0.4</span></div>
      <div className="topbar-actions">
        <button className="save-button" onClick={saveNow} aria-label="Save settings">
          {saving ? 'SAVING' : 'SAVE'}
        </button>
        <CircleUserRound />
      </div>
    </header>
  )
}

function Sidebar({ page, setPage }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand"><strong>SCAREDX</strong><span>INDUSTRIAL MONITOR</span></div>
      <nav>
        {pages.map(({ id, label, icon: Icon }) => (
          <button key={id} className={page === id ? 'active' : ''} onClick={() => setPage(id)}>
            <Icon /> <span>{label}</span>
          </button>
        ))}
      </nav>
    </aside>
  )
}

function BridgeNotice({ bridge }) {
  if (bridge.state === 'local') return null
  return (
    <aside className={`bridge-notice ${bridge.state}`} aria-live="polite">
      <strong>{bridge.state === 'connected' ? 'Local Bridge Connected' : 'Local Bridge'}</strong>
      <span>{bridge.detail}</span>
    </aside>
  )
}

function Overview({ status, refreshStatus, notify }) {
  const hardwareConnected = status.hid === 'connected'
  const requestHardware = async (action) => {
    try {
      await (action === 'connect' ? api.connectHardware() : api.disconnectHardware())
      await refreshStatus()
      notify(action === 'connect' ? 'Hardware connected.' : 'Hardware disconnected.')
    } catch (error) {
      notify(error.message, 'error')
      refreshStatus()
    }
  }

  return (
    <section className="overview-screen">
      <p className="eyebrow">SYSTEM OVERVIEW</p>
      <Panel title="Hardware Status" className="status-panel">
        <div className="hardware-actions">
          <button
            disabled={!status.hardware_controls || hardwareConnected}
            title={status.hardware_controls ? 'Connect HID device' : 'Start the full runtime to control hardware'}
            onClick={() => requestHardware('connect')}
          >Connect</button>
          <button
            disabled={!status.hardware_controls || !hardwareConnected}
            title={status.hardware_controls ? 'Disconnect HID device' : 'Start the full runtime to control hardware'}
            onClick={() => requestHardware('disconnect')}
          >Disconnect</button>
        </div>
        <StatusRow label="HID Device" value={upperStatus(status.hid)} dot={hardwareConnected} />
        <StatusRow label="Authorization" value={upperStatus(status.auth)} dot={status.auth === 'ready'} />
        <StatusRow label="Capture" value={upperStatus(status.capture)} dot={status.capture === 'active'} />
        <StatusRow label="Last Command" value={status.last_command?.at ? timeStamp(status.last_command.at) : '--:--:--.---'} />
        <StatusRow label="Last Reload" value={status.last_reload ? timeStamp(status.last_reload) : '--:--:--.---'} />
        <StatusRow label="Smoothing Filter" value={upperStatus(status.smoothing)} />
        <StatusRow label="Controller" value={upperStatus(status.runtime)} />
      </Panel>
      <div className="overview-grid">
        <Panel title="Performance Metrics" className="metric-card">
          <div className="metric-copy">Uptime: {elapsedLabel(status.started_at)}</div>
        </Panel>
        <Panel title="Active Profile" className="metric-card">
          <div className="metric-copy accent">{status.active_profile || 'Default'}</div>
        </Panel>
      </div>
    </section>
  )
}

function SettingsPage({ spec, config, queuePatch, notify }) {
  return (
    <section className="settings-screen">
      <h1>{spec.title}</h1>
      <p>{spec.subtitle}</p>
      <Panel title={spec.title} help>
        <FieldRows section={spec.section} fields={spec.fields} values={config[spec.section] || {}} queuePatch={queuePatch} notify={notify} />
        {spec.secondary && (
          <div className="secondary-fields">
            <FieldRows
              section={spec.secondary.section}
              fields={spec.secondary.fields}
              values={config[spec.secondary.section] || {}}
              queuePatch={queuePatch}
              notify={notify}
            />
          </div>
        )}
        {spec.tertiary && (
          <div className="secondary-fields">
            <FieldRows
              section={spec.tertiary.section}
              fields={spec.tertiary.fields}
              values={config[spec.tertiary.section] || {}}
              queuePatch={queuePatch}
              notify={notify}
            />
          </div>
        )}
      </Panel>
    </section>
  )
}

function FieldRows({ section, fields, values, queuePatch, notify }) {
  return fields.map(([key, label, help, kind, extra]) => (
    <div className="field-row" key={`${section}.${key}`}>
      <div>
        <label>{label}</label>
        <small>{help}</small>
      </div>
      <FieldInput kind={kind} extra={extra} value={values[key]} notify={notify} onChange={(value) => queuePatch(section, key, value)} />
    </div>
  ))
}

function FieldInput({ kind, extra, value, onChange, notify }) {
  if (kind === 'toggle') {
    return <button className={`switch ${value ? 'on' : ''}`} onClick={() => onChange(!value)} aria-label="Toggle value" />
  }
  if (kind === 'keybind') {
    return <KeybindRecorder value={value} onChange={onChange} notify={notify} />
  }
  if (kind === 'select') {
    return <select value={value || ''} onChange={(event) => onChange(event.target.value)}>{extra.map((item) => <option key={item}>{item}</option>)}</select>
  }
  if (kind === 'hsv') {
    const items = Array.isArray(value) ? value : [0, 0, 0]
    return (
      <div className="hsv-input">
        {items.map((item, index) => (
          <input
            key={index}
            type="number"
            value={item}
            onChange={(event) => onChange(items.map((current, itemIndex) => itemIndex === index ? Number(event.target.value) : current))}
          />
        ))}
      </div>
    )
  }
  if (kind === 'range') {
    const text = Array.isArray(value) ? value.join(', ') : value || ''
    return <input value={text} onChange={(event) => onChange(event.target.value)} />
  }
  return (
    <div className="value-input">
      <input
        type={kind === 'number' ? 'number' : 'text'}
        value={value ?? ''}
        onChange={(event) => onChange(kind === 'number' ? Number(event.target.value) : event.target.value)}
      />
      {extra && <span>{extra}</span>}
    </div>
  )
}

function KeybindRecorder({ value, onChange, notify }) {
  const [recording, setRecording] = useState(false)

  useEffect(() => {
    if (!recording) return undefined

    const onKeyDown = (event) => {
      event.preventDefault()
      event.stopPropagation()
      if (event.key === 'Escape') {
        setRecording(false)
        return
      }

      const keybind = browserKeybind(event)
      if (!keybind) {
        notify?.('Unsupported keybind.', 'error')
        return
      }
      onChange(keybind)
      setRecording(false)
    }

    const onMouseDown = (event) => {
      const keybind = mouseKeybind(event.button)
      if (!keybind) {
        notify?.('Unsupported mouse button.', 'error')
        return
      }
      event.preventDefault()
      event.stopPropagation()
      onChange(keybind)
      setRecording(false)
    }

    const onContextMenu = (event) => event.preventDefault()
    window.addEventListener('keydown', onKeyDown, true)
    window.addEventListener('mousedown', onMouseDown, true)
    window.addEventListener('contextmenu', onContextMenu, true)
    return () => {
      window.removeEventListener('keydown', onKeyDown, true)
      window.removeEventListener('mousedown', onMouseDown, true)
      window.removeEventListener('contextmenu', onContextMenu, true)
    }
  }, [notify, onChange, recording])

  return (
    <button
      className={`keybind-recorder ${recording ? 'recording' : ''}`}
      aria-label="Record keybind"
      title={recording ? 'Press a supported key or mouse button. Escape cancels.' : 'Click to record a keybind.'}
      onClick={() => setRecording(true)}
    >
      {recording ? 'RECORDING' : String(value || '--').toUpperCase()}
    </button>
  )
}

function browserKeybind(event) {
  if (codedKeybinds[event.code]) return codedKeybinds[event.code]
  if (/^F(?:[1-9]|1[0-2])$/.test(event.key)) return event.key.toLowerCase()
  if (/^[a-z]$/i.test(event.key)) return event.key.toLowerCase()
  if (/^[0-9]$/.test(event.key)) return event.key
  if (event.key === 'Shift') return 'shift'
  return keyboardKeybinds[event.key]
}

function mouseKeybind(button) {
  if (button === 0) return 'mouse button 1'
  if (button === 1) return 'mmouse'
  if (button === 2) return 'mouse button 2'
  if (button === 3) return 'mouse button 4'
  if (button === 4) return 'mouse button 5'
  return ''
}

function FlasherPage({ flasher, ports, refreshFlasher, refreshPorts, notify }) {
  const status = flasher || { job: 'loading', logs: [], authenticated: false }
  const busy = ['preparing', 'downloading', 'flashing'].includes(status.job)
  const firmwareOptions = status.firmware_options || []
  const selectedFirmwareId = status.selected_firmware?.id || firmwareOptions[0]?.id || ''
  const selectedFirmware = status.selected_firmware || firmwareOptions.find((item) => item.id === selectedFirmwareId) || {}
  const firmwareNeedsAuth = selectedFirmware.source === 'google_drive'
  const action = async (label, request) => {
    try {
      await request()
      await refreshFlasher()
      notify(label)
    } catch (error) {
      notify(error.message, 'error')
      refreshFlasher()
    }
  }
  const chooseFirmware = async (event) => {
    try {
      await api.selectFirmware(event.target.value)
      await refreshFlasher()
      notify('Firmware target selected.')
    } catch (error) {
      notify(error.message, 'error')
      refreshFlasher()
    }
  }
  const checks = [
    ...(firmwareNeedsAuth ? [['Authenticated', status.authenticated]] : []),
    ['CLI Ready', status.cli_ready],
    ['Firmware Ready', status.firmware_ready],
    ['Bootloader Port', Boolean(status.last_port)],
  ]
  return (
    <section className="flasher-screen">
      <div className="page-head">
        <div><h1>Arduino Flasher</h1><p>Flash the supported board firmware through the local controller.</p></div>
        <button onClick={() => { refreshFlasher(); refreshPorts() }}>Refresh</button>
      </div>
      <div className="flasher-grid">
        <Panel title="Flash Workflow" className="flasher-main">
          <div className="flasher-state">
            <span>Current Job</span>
            <strong>{upperStatus(status.job)}</strong>
          </div>
          {status.error && <div className="flasher-error">{status.error}</div>}
          <label className="firmware-select">
            <span>Firmware</span>
            <select value={selectedFirmwareId} disabled={busy || !firmwareOptions.length} onChange={chooseFirmware}>
              {firmwareOptions.map((option) => (
                <option key={option.id} value={option.id}>{option.label}</option>
              ))}
            </select>
          </label>
          <div className="flasher-checks">
            {checks.map(([label, ok]) => (
              <div className={ok ? 'ok' : ''} key={label}><i /> {label}</div>
            ))}
          </div>
          <div className="flasher-actions">
            <button disabled={busy} onClick={() => action('Preparing flasher.', api.prepareFlasher)}>Prepare CLI</button>
            <button disabled={busy || (firmwareNeedsAuth && !status.authenticated)} onClick={() => action('Preparing firmware.', api.downloadFirmware)}>Prepare Firmware</button>
            <button disabled={busy || !status.cli_ready || !status.firmware_ready} onClick={() => action('Waiting for bootloader.', api.flashFirmware)}>Flash</button>
            <button disabled={!busy} onClick={() => action('Flasher cancelled.', api.cancelFlasher)}>Cancel</button>
          </div>
          <p className="flasher-hint">When Flash starts, double press the board reset button quickly and leave the cable connected until upload finishes.</p>
        </Panel>
        <Panel title="Firmware Target" className="flasher-side">
          <StatusRow label="Selected" value={selectedFirmware.label || 'NONE'} />
          <StatusRow label="Board" value={status.fqbn || 'arduino:avr:leonardo'} />
          <StatusRow label="Version" value={status.firmware?.version || 'NOT READY'} />
          <StatusRow label="File" value={status.firmware?.filename || 'NONE'} />
          <StatusRow label="Last Port" value={status.last_port || 'NONE'} />
          <div className="port-list">
            <div><strong>Detected Ports</strong><button onClick={refreshPorts}>Refresh Ports</button></div>
            {ports.length ? ports.map((port) => <span key={port}>{port}</span>) : <em>No ports listed.</em>}
          </div>
        </Panel>
      </div>
      <Panel title="Flasher Log">
        <div className="log-viewer flasher-log">
          {(status.logs || []).map((entry) => (
            <div key={`${entry.at}-${entry.message}`} className={`log-line ${entry.level}`}>[{upperStatus(entry.level)}] {entry.message}</div>
          ))}
        </div>
      </Panel>
    </section>
  )
}

function LogPage({ logs, refreshLogs }) {
  const [query, setQuery] = useState('')
  const [level, setLevel] = useState('ALL')
  const filtered = logs.filter((entry) => {
    return (level === 'ALL' || entry.level === level) && entry.message.toLowerCase().includes(query.toLowerCase())
  })
  return (
    <section className="logs-screen">
      <div className="page-head">
        <div><h1>Logs</h1><p>Recent local controller and runtime events.</p></div>
        <button onClick={refreshLogs}>Refresh</button>
      </div>
      <Panel title="Runtime Log">
        <div className="log-controls">
          <input placeholder="Search logs" value={query} onChange={(event) => setQuery(event.target.value)} />
          <select value={level} onChange={(event) => setLevel(event.target.value)}>
            {['ALL', 'INFO', 'WARNING', 'ERROR'].map((item) => <option key={item}>{item}</option>)}
          </select>
        </div>
        <div className="log-viewer">{filtered.map((entry) => <div key={`${entry.at}-${entry.message}`} className={`log-line ${entry.level.toLowerCase()}`}>[{entry.level}] {entry.message}</div>)}</div>
      </Panel>
    </section>
  )
}

function MobileAccessPage({ access, refreshAccess }) {
  const command = access?.ssh_command || 'ssh -L 8765:127.0.0.1:8765 USERNAME_PC@IP_PC'
  const dashboardUrl = access?.dashboard_url || 'http://127.0.0.1:8765'
  const ips = access?.lan_ips || []
  return (
    <section className="mobile-screen">
      <div className="page-head">
        <div>
          <h1>Mobile Access</h1>
          <p>Open this local dashboard from a phone through a private OpenSSH tunnel.</p>
        </div>
        <button onClick={refreshAccess}>Refresh</button>
      </div>
      <div className="mobile-grid">
        <Panel title="SSH Tunnel">
          <div className="command-block">
            <span>Run from phone SSH client</span>
            <code>{command}</code>
          </div>
          <div className="mobile-note">
            Dashboard stays bound to the PC loopback address. The phone reaches it through SSH forwarding, not by exposing the dashboard to the LAN.
          </div>
        </Panel>
        <Panel title="Phone URL">
          <div className="command-block compact">
            <span>Open in phone browser</span>
            <code>{dashboardUrl}</code>
          </div>
          <div className="mobile-facts">
            <StatusRow label="PC Host" value={access?.hostname || 'UNKNOWN'} />
            <StatusRow label="Windows User" value={access?.username || 'UNKNOWN'} />
            <StatusRow label="SSH Port" value={String(access?.ssh_port || 22)} />
          </div>
        </Panel>
      </div>
      <Panel title="Detected PC Addresses">
        <div className="ip-list">
          {ips.length ? ips.map((ip) => <span key={ip}>{ip}</span>) : <em>No LAN IPv4 address detected. Replace PC_IP manually.</em>}
        </div>
      </Panel>
      <Panel title="Operational Notes">
        <div className="mobile-notes">
          <p>OpenSSH Server must be enabled on Windows and allowed through firewall port 22.</p>
          <p>This does not change capture, input polling, hardware routing, or dashboard binding behavior.</p>
          <p>Performance impact should be tiny because only dashboard HTTP traffic is forwarded.</p>
        </div>
      </Panel>
    </section>
  )
}

function ProfilesPage({ profiles, refreshProfiles, refreshStatus, setConfig, notify }) {
  const [name, setName] = useState('')
  const fileRef = useRef(null)
  const cards = profiles.length ? profiles : [{ name: 'Default', modified_at: new Date().toISOString(), active: true, virtual: true }]

  const createProfile = async () => {
    if (!name) return notify('Profile name required.', 'error')
    try {
      await api.createProfile(name)
      setName('')
      refreshProfiles()
      notify('Profile saved.')
    } catch (error) {
      notify(error.message, 'error')
    }
  }

  const importFile = async (file) => {
    if (!file) return
    try {
      await api.importProfile(file.name.replace(/\.(ini|json)$/i, ''), await file.text())
      refreshProfiles()
      notify('Profile imported.')
    } catch (error) {
      notify(error.message, 'error')
    }
  }

  return (
    <section className="profiles-screen">
      <div className="profiles-head">
        <div><h1>Configuration Profiles</h1><p>Manage active presets and configuration states.</p></div>
        <div className="new-profile">
          <input placeholder="Profile name" value={name} onChange={(event) => setName(event.target.value)} />
          <button onClick={createProfile}><Plus /> New Profile</button>
        </div>
      </div>
      <div className="profile-grid">
        {cards.map((profile) => (
          <article className={`profile-card ${profile.active ? 'active' : ''}`} key={profile.name}>
            <header><strong>{profile.name}</strong>{profile.active && <span><i /> Active</span>}</header>
            <p>Modified: {dateLabel(profile.modified_at)}</p>
            <hr />
            <div>
              <button disabled={profile.virtual} onClick={async () => {
                try {
                  const result = await api.loadProfile(profile.name)
                  setConfig(result.config)
                  refreshProfiles()
                  refreshStatus()
                  notify('Profile loaded.')
                } catch (error) {
                  notify(error.message, 'error')
                }
              }}>Load</button>
              <a className={profile.virtual ? 'disabled' : ''} href={profile.virtual ? undefined : api.exportProfileUrl(profile.name)}>Export</a>
              <button className="danger" disabled={profile.virtual} onClick={async () => {
                try {
                  await api.deleteProfile(profile.name)
                  refreshProfiles()
                  notify('Profile deleted.')
                } catch (error) {
                  notify(error.message, 'error')
                }
              }}><Trash2 /></button>
            </div>
          </article>
        ))}
      </div>
      <p className="import-title">Import Profile</p>
      <button className="dropzone" onClick={() => fileRef.current?.click()} onDrop={(event) => {
        event.preventDefault()
        importFile(event.dataTransfer.files[0])
      }} onDragOver={(event) => event.preventDefault()}>
        <FileUp />
        <strong>Drop .ini here</strong>
        <span>or click to browse local files</span>
      </button>
      <input ref={fileRef} hidden type="file" accept=".ini" onChange={(event) => importFile(event.target.files[0])} />
    </section>
  )
}

function Panel({ title, help, children, className = '' }) {
  return <article className={`panel ${className}`}><h2>{title}{help && <span>?</span>}</h2>{children}</article>
}

function StatusRow({ label, value, dot }) {
  return <div className="status-row"><span>{label}</span><strong>{value}{dot && <i />}</strong></div>
}

function Toast({ message, kind }) {
  return <div className={`toast ${kind}`}><CircleCheck /> {message}</div>
}

function upperStatus(value) {
  return String(value || 'pending').toUpperCase()
}

function dateLabel(value) {
  return new Date(value).toISOString().slice(0, 10)
}

function timeStamp(value) {
  const date = new Date(value)
  return `${date.toTimeString().slice(0, 8)}.${String(date.getMilliseconds()).padStart(3, '0')}`
}

function elapsedLabel(value) {
  if (!value) return '--'
  const seconds = Math.max(0, Math.round((Date.now() - new Date(value).getTime()) / 1000))
  if (seconds < 60) return `${seconds}s`
  return `${Math.floor(seconds / 60)}m ${seconds % 60}s`
}
