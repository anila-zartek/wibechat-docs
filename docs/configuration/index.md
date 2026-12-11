<!-- https://developer.wibechat.com/configuration/ -->
# Configuration

Setup guides and configuration reference.

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `WIBECHAT_CHAT_API_KEY` | Required | Your chat key from the [dashboard](https://dashboard.wibechat.com) (`wb_chat_` prefix). Server only. |
| `WIBECHAT_CALL_API_KEY` | Optional | Your call key (`wb_call_` prefix), for audio and video calls. Server only. |

Never give these a `NEXT_PUBLIC_` prefix or put them in browser or mobile app code. Older guides used `NEXT_PUBLIC_WIBECHAT_CHAT_API_KEY`: move the key to the server as shown in the [Quick Start](https://developer.wibechat.com/quickstart/).

> **Keys stay on your backend:** Neither key is safe in the browser: anyone who reads it can act as your whole organization. For chat in the app, your backend hands each logged-in user their own [chat login](https://developer.wibechat.com/chat/#chat-in-app), and the app signs in with that. For calls, your backend creates a call token.

## WibeChatProvider Options

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `apiKey` | `string` | Required | — | In a browser app, any text (for example `"wb_proxy"`) together with `baseUrl` pointing at your own server route that adds the real key. Never pass a real key here in code that runs in the browser. |
| `baseUrl` | `string` | Optional | `'https://api.chat.zartek.in'` | API base URL. In a browser app, set it to your own site (`window.location.origin`) so requests go through your server route, which adds the key. |
| `timeout` | `number` | Optional | `30000` | Request timeout in milliseconds |
| `connectRealTime` | `boolean` | Optional | `false` | Auto-connect to SSE on mount |
| `colorScheme` | `'light' \| 'dark' \| 'auto'` | Optional | `'light'` | Color scheme for built-in components |
| `theme` | `WibeChatTheme` | Optional | — | Custom theme overrides |

## Theming

Override the default theme by passing a `theme` object to `WibeChatProvider`, or override CSS custom properties directly.

`app/layout.tsx`:

```tsx
<WibeChatProvider
  apiKey="wb_proxy"
  baseUrl={baseUrl} // your own site, as in the Quick Start
  theme={{
    colorPrimary: '#0E7C86',
    colorPrimaryHover: '#096169',
    colorBg: '#ffffff',
    colorBgSecondary: '#f8fafc',
    colorText: '#0f172a',
    colorTextSecondary: '#64748b',
    colorBorder: '#e2e8f0',
    radius: '8px',
    fontFamily: "'Inter', system-ui, sans-serif",
    sidebarWidth: '280px',
  }}
>
  {children}
</WibeChatProvider>
```

## CSS Custom Properties

All components use CSS custom properties prefixed with `--wc-`. Override them in your stylesheet for global theming.

| Property | Default | Description |
|---|---|---|
| `--wc-color-primary` | `#6366f1` | Primary/accent color |
| `--wc-color-primary-hover` | `#4f46e5` | Hover state |
| `--wc-color-bg` | `#ffffff` | Background |
| `--wc-color-bg-secondary` | `#f8fafc` | Sidebar background |
| `--wc-color-text` | `#0f172a` | Primary text |
| `--wc-color-text-secondary` | `#64748b` | Secondary text |
| `--wc-color-border` | `#e2e8f0` | Borders |
| `--wc-color-online` | `#22c55e` | Online status indicator |
| `--wc-color-idle` | `#f59e0b` | Idle status indicator |
| `--wc-color-offline` | `#94a3b8` | Offline status indicator |
| `--wc-radius` | `8px` | Border radius |
| `--wc-font-family` | System fonts | Font stack |
| `--wc-sidebar-width` | `280px` | Sidebar width |

## Call Screen

The call screen is part of the SDKs: `<CallRoom>` in `@wibechat/react` and `WibeChatCall` in `wibechat_flutter`. There is nothing else to install. Calls connect to the WibeChat call server at `wss://call.wibechat.com`, which is the default `serverUrl`.

> **One stylesheet:** In React, the call screen's styles ship in `@wibechat/react/styles.css`, the same stylesheet as the chat components. Import it once in your app.
