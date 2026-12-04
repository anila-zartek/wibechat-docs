// WibeChat docs MCP server: lets AI tools (Claude, Cursor, VS Code, Windsurf...) search
// and read the WibeChat developer docs. Served by Vercel at /api/mcp and /mcp.
//
// Protocol: MCP over Streamable HTTP, stateless. Every POST carries one JSON-RPC
// message (or a batch) and gets a JSON answer; no sessions, no server-sent stream.
// Read-only and public: it only returns documentation. No keys, no user data.
//
// The docs come from _docs.json, which build.py writes from src/index.html.
// Do not edit _docs.json by hand.

const DOCS = require("./_docs.json");

const SERVER_INFO = { name: "wibechat-docs", title: "WibeChat Docs", version: "1.0.0" };
const PROTOCOL_VERSIONS = ["2025-06-18", "2025-03-26", "2024-11-05"];
const INSTRUCTIONS =
  "WibeChat adds chat and audio/video calls to apps. Use search_wibechat_docs to find how to do something, " +
  "get_wibechat_page to read a whole page, and get_wibechat_integration_rules before writing integration code. " +
  "Always keep WibeChat API keys on the server: the chat key (wb_chat_) is for chat, the call key (wb_call_) for calls.";

const PAGE_IDS = DOCS.pages.map((p) => p.id);

const TOOLS = [
  {
    name: "search_wibechat_docs",
    title: "Search the WibeChat docs",
    description:
      "Search the WibeChat developer documentation (SDKs for React, JavaScript, Python, Flutter; REST API; chat; " +
      "calls; real-time events; webhooks; errors; keys). Returns the best matching parts with their links. " +
      "Use it for any question about integrating WibeChat.",
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", description: "What to look for, e.g. \"call token endpoint in Django\" or \"403 error\"." },
        platform: {
          type: "string",
          description: "Optional: prefer this platform, e.g. React, Python, Flutter, JavaScript, REST API, Django, FastAPI.",
        },
        limit: { type: "integer", minimum: 1, maximum: 10, description: "How many results (default 5)." },
      },
      required: ["query"],
    },
    annotations: { readOnlyHint: true, openWorldHint: false },
  },
  {
    name: "get_wibechat_page",
    title: "Read a WibeChat docs page",
    description: "Return one whole page of the WibeChat docs as Markdown. Pages: " + PAGE_IDS.join(", ") + ".",
    inputSchema: {
      type: "object",
      properties: { page: { type: "string", enum: PAGE_IDS, description: "The page id." } },
      required: ["page"],
    },
    annotations: { readOnlyHint: true, openWorldHint: false },
  },
  {
    name: "list_wibechat_pages",
    title: "List the WibeChat docs pages",
    description: "List every page of the WibeChat docs with a one-line description.",
    inputSchema: { type: "object", properties: {} },
    annotations: { readOnlyHint: true, openWorldHint: false },
  },
  {
    name: "get_wibechat_integration_rules",
    title: "WibeChat integration rules",
    description:
      "The rules an AI coding tool must follow when writing WibeChat code: which key to use for what, keeping keys " +
      "on the server, the call token flow, the real SDK methods, error handling and webhook checks.",
    inputSchema: { type: "object", properties: {} },
    annotations: { readOnlyHint: true, openWorldHint: false },
  },
];

// ---------------------------------------------------------------------------
// Search: BM25 over the pieces of every page, with a bonus for words in the heading.
// ---------------------------------------------------------------------------
const STOP = new Set(
  "a an and are as at be by can do does for from how i in is it my of on or the to use using what when with you your"
    .split(" "),
);
const tokens = (text) =>
  (text.toLowerCase().match(/[a-z0-9_]+/g) || []).filter((t) => t.length > 1 && !STOP.has(t));

const INDEX = DOCS.chunks.map((c) => {
  const body = tokens(c.text);
  const head = tokens(`${c.title} ${c.heading}`);
  const tf = new Map();
  for (const t of body) tf.set(t, (tf.get(t) || 0) + 1);
  return { chunk: c, tf, len: body.length, head: new Set(head) };
});
const AVG_LEN = INDEX.reduce((s, d) => s + d.len, 0) / INDEX.length;
const DF = new Map();
for (const d of INDEX) for (const t of d.tf.keys()) DF.set(t, (DF.get(t) || 0) + 1);

function search(query, platform, limit) {
  const terms = [...new Set(tokens(query))];
  if (!terms.length) return [];
  const want = platform ? platform.toLowerCase() : "";
  const N = INDEX.length;
  const scored = INDEX.map((d) => {
    let score = 0;
    for (const t of terms) {
      const f = d.tf.get(t) || 0;
      const idf = Math.log(1 + (N - (DF.get(t) || 0) + 0.5) / ((DF.get(t) || 0) + 0.5));
      if (f) score += idf * ((f * 2.2) / (f + 1.2 * (0.25 + 0.75 * (d.len / AVG_LEN))));
      if (d.head.has(t)) score += idf * 1.5;
    }
    if (score && want && d.chunk.heading.toLowerCase().includes(want)) score *= 1.6;
    return { d, score };
  });
  return scored
    .filter((s) => s.score > 0)
    .sort((a, b) => b.score - a.score)
    .slice(0, limit)
    .map((s) => s.d.chunk);
}

const MAX_RESULT_CHARS = 6000;

function callTool(name, args) {
  args = args || {};
  if (name === "search_wibechat_docs") {
    const query = String(args.query || "").trim();
    if (!query) return toolError("Give a query, for example \"how do I create a call token?\".");
    const limit = Math.min(Math.max(parseInt(args.limit, 10) || 5, 1), 10);
    const hits = search(query, args.platform ? String(args.platform) : "", limit);
    if (!hits.length) {
      return textResult(
        `Nothing in the WibeChat docs matches "${query}". Try other words, or list_wibechat_pages to see what is covered.`,
      );
    }
    const parts = hits.map((c, i) => {
      const text = c.text.length > MAX_RESULT_CHARS ? c.text.slice(0, MAX_RESULT_CHARS) + "\n\n[...cut; read the whole page with get_wibechat_page]" : c.text;
      return `### Result ${i + 1}: ${c.title} — ${c.heading}\nLink: ${c.url}\nPage id: ${c.page}\n\n${text}`;
    });
    return textResult(parts.join("\n\n---\n\n"));
  }
  if (name === "get_wibechat_page") {
    const page = DOCS.pages.find((p) => p.id === String(args.page || ""));
    if (!page) return toolError(`Unknown page. Use one of: ${PAGE_IDS.join(", ")}.`);
    return textResult(`Link: ${page.url}\n\n${page.markdown}`);
  }
  if (name === "list_wibechat_pages") {
    return textResult(DOCS.pages.map((p) => `- ${p.id}: ${p.title} — ${p.description} (${p.url})`).join("\n"));
  }
  if (name === "get_wibechat_integration_rules") {
    return textResult(DOCS.rules);
  }
  return null;
}

const textResult = (text) => ({ content: [{ type: "text", text }] });
const toolError = (text) => ({ content: [{ type: "text", text }], isError: true });

// ---------------------------------------------------------------------------
// JSON-RPC
// ---------------------------------------------------------------------------
const ok = (id, result) => ({ jsonrpc: "2.0", id, result });
const fail = (id, code, message) => ({ jsonrpc: "2.0", id: id === undefined ? null : id, error: { code, message } });

function handle(msg) {
  if (!msg || msg.jsonrpc !== "2.0" || typeof msg.method !== "string") {
    return fail(msg && msg.id, -32600, "Invalid request");
  }
  const isNotification = msg.id === undefined || msg.id === null;
  const { method, params = {} } = msg;
  if (isNotification) return null; // notifications/initialized and the like: nothing to answer

  switch (method) {
    case "initialize": {
      const asked = params.protocolVersion;
      return ok(msg.id, {
        protocolVersion: PROTOCOL_VERSIONS.includes(asked) ? asked : PROTOCOL_VERSIONS[0],
        capabilities: { tools: { listChanged: false } },
        serverInfo: SERVER_INFO,
        instructions: INSTRUCTIONS,
      });
    }
    case "ping":
      return ok(msg.id, {});
    case "tools/list":
      return ok(msg.id, { tools: TOOLS });
    case "tools/call": {
      const result = callTool(params.name, params.arguments);
      return result ? ok(msg.id, result) : fail(msg.id, -32602, `Unknown tool: ${params.name}`);
    }
    case "resources/list":
      return ok(msg.id, { resources: [] });
    case "prompts/list":
      return ok(msg.id, { prompts: [] });
    default:
      return fail(msg.id, -32601, `Method not found: ${method}`);
  }
}

async function readBody(req) {
  if (req.body !== undefined && req.body !== null && typeof req.body !== "string" && !Buffer.isBuffer(req.body)) {
    return req.body;
  }
  let raw = typeof req.body === "string" ? req.body : Buffer.isBuffer(req.body) ? req.body.toString("utf8") : "";
  if (!raw) {
    const chunks = [];
    for await (const chunk of req) chunks.push(chunk);
    raw = Buffer.concat(chunks).toString("utf8");
  }
  return JSON.parse(raw);
}

function send(res, status, body) {
  res.statusCode = status;
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type, Accept, Mcp-Session-Id, Mcp-Protocol-Version");
  res.setHeader("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
  if (body === undefined) return res.end();
  res.setHeader("Content-Type", "application/json");
  res.end(JSON.stringify(body));
}

module.exports = async function mcp(req, res) {
  if (req.method === "OPTIONS") return send(res, 204);
  if (req.method === "GET") {
    // This server does not stream; a plain GET gets a short description instead.
    const wantsStream = String(req.headers.accept || "").includes("text/event-stream");
    if (wantsStream) return send(res, 405, fail(null, -32000, "This server does not offer a server-sent event stream."));
    return send(res, 200, {
      name: SERVER_INFO.title,
      description: "MCP server for the WibeChat developer docs. Add this address to your AI tool as an HTTP MCP server.",
      url: `${DOCS.site}/mcp`,
      tools: TOOLS.map((t) => t.name),
      docs: `${DOCS.site}/ai/`,
    });
  }
  if (req.method !== "POST") return send(res, 405, fail(null, -32000, "Use POST."));

  let payload;
  try {
    payload = await readBody(req);
  } catch (e) {
    return send(res, 400, fail(null, -32700, "Parse error"));
  }
  if (Array.isArray(payload)) {
    const answers = payload.map(handle).filter(Boolean);
    return answers.length ? send(res, 200, answers) : send(res, 202);
  }
  const answer = handle(payload);
  return answer ? send(res, 200, answer) : send(res, 202);
};

// For tests: node -e "require('./docs/api/mcp.js').handle(...)"
module.exports.handle = handle;
module.exports.search = search;
