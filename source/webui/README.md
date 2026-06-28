# ScaredX Web Controller UI

This repository surface contains the React/Vite dashboard only. It can be served
locally by the ScaredX controller or deployed as a static frontend on Vercel.
The Python runtime, HID communication, profiles, logs, and active `settings.ini`
stay on the same PC as the local controller.

## Local frontend

```powershell
npm install
npm run dev
```

Vite development uses the local controller proxy for `/api`. A built UI served
by the Python controller also keeps same-origin `/api` requests.

## Vercel bridge

The hosted UI calls the loopback controller on the PC that opened the page:

```text
http://127.0.0.1:8765/api
```

Deploy this directory as a Vite project in Vercel. The frontend automatically
uses the loopback API when it is opened from a non-local host. You can override
that deploy-time base with:

```text
VITE_CONTROLLER_API_BASE=http://127.0.0.1:8765/api
```

After Vercel gives the production URL, enter its exact origin in the local
controller System page or in `settings.ini`:

```ini
[Controller]
allowed-origin = https://your-project.vercel.app
```

Only that exact HTTPS origin receives CORS permission. Preview deployment URLs
remain blocked until explicitly configured. The hosted page still needs the
local controller running and the browser must allow the page to reach loopback.
