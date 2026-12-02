// guestbook api for fionahoang.dev
// the site itself is static on github pages so names need somewhere else to live
// this worker keeps them in cloudflare kv which is free at this scale
//
// GET    /entries        newest entries first
// POST   /entries        sign the guestbook  { name, note, website }
// DELETE /entries/:id    remove one entry    needs Authorization: Bearer ADMIN_TOKEN

import { validate } from "./validate.js";

// all entries sit under one key since the list stays small
// a read modify write race could drop a signature but that is fine for a guestbook
const KEY = "entries";
const KEEP = 500; // oldest entries fall off past this
const SHOW = 120; // how many the page gets back
const WAIT = 600; // seconds between signatures from one visitor
const DAILY_CAP = 300; // backstop if a script gets past the per visitor limit

const ORIGINS = [
  "https://fionahoang.dev",
  "https://www.fionahoang.dev",
  "https://hhpfiona.github.io",
];

// localhost is allowed so the page can be tested before publishing
function allowed(origin) {
  return ORIGINS.includes(origin) || /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin || "");
}

function cors(origin) {
  return allowed(origin)
    ? {
        "Access-Control-Allow-Origin": origin,
        "Access-Control-Allow-Methods": "GET, POST, DELETE, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type, Authorization",
        "Access-Control-Max-Age": "86400",
        Vary: "Origin",
      }
    : { Vary: "Origin" };
}

function json(body, status, origin, extra = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", ...cors(origin), ...extra },
  });
}

// ip addresses are hashed before they touch storage so kv never holds one in the clear
async function visitorKey(request, env) {
  const ip = request.headers.get("CF-Connecting-IP") || "unknown";
  const data = new TextEncoder().encode(`${env.SALT || "guestbook"}:${ip}`);
  const digest = await crypto.subtle.digest("SHA-256", data);
  return "rl:" + [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("").slice(0, 32);
}

async function load(env) {
  return (await env.GUESTBOOK.get(KEY, "json")) || [];
}

// only the fields the page needs go out so nothing internal leaks
function publicView(e) {
  return { id: e.id, name: e.name, note: e.note, ts: e.ts };
}

async function sign(request, env, origin) {
  // browsers always send an origin on cross site posts so a missing one means a script
  if (!allowed(origin)) return json({ error: "Not allowed." }, 403, origin);

  const raw = await request.text();
  if (raw.length > 2048) return json({ error: "That's a lot of words." }, 413, origin);
  let body;
  try {
    body = JSON.parse(raw);
  } catch {
    return json({ error: "Couldn't read that." }, 400, origin);
  }

  // hidden field that people never see but form filling bots do
  // pretend it worked so the bot has nothing to adjust
  if (body && body.website) return json({ ok: true }, 200, origin);

  const v = validate(body);
  if (!v.ok) return json({ error: v.error }, 400, origin);

  const rl = await visitorKey(request, env);
  if (await env.GUESTBOOK.get(rl)) {
    return json({ error: "One signature every ten minutes, please." }, 429, origin);
  }

  const day = "day:" + new Date().toISOString().slice(0, 10);
  const count = Number((await env.GUESTBOOK.get(day)) || 0);
  if (count >= DAILY_CAP) return json({ error: "The guestbook is full for today. Try tomorrow." }, 503, origin);

  const entry = { id: crypto.randomUUID().slice(0, 8), name: v.name, note: v.note, ts: Date.now() };
  const entries = await load(env);
  entries.unshift(entry);
  await env.GUESTBOOK.put(KEY, JSON.stringify(entries.slice(0, KEEP)));

  // kv needs a ttl of at least 60 seconds so both limits clear themselves
  await env.GUESTBOOK.put(rl, "1", { expirationTtl: WAIT });
  await env.GUESTBOOK.put(day, String(count + 1), { expirationTtl: 60 * 60 * 48 });

  return json({ ok: true, entry: publicView(entry) }, 201, origin);
}

async function remove(request, env, origin, id) {
  const auth = request.headers.get("Authorization") || "";
  // with no token set deleting is impossible rather than open to everyone
  if (!env.ADMIN_TOKEN || auth !== `Bearer ${env.ADMIN_TOKEN}`) return json({ error: "Not allowed." }, 401, origin);
  const entries = await load(env);
  const next = entries.filter((e) => e.id !== id);
  if (next.length === entries.length) return json({ error: "No entry with that id." }, 404, origin);
  await env.GUESTBOOK.put(KEY, JSON.stringify(next));
  return json({ ok: true, removed: id }, 200, origin);
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin");
    const { pathname } = new URL(request.url);

    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(origin) });

    if (pathname === "/entries" && request.method === "GET") {
      const entries = (await load(env)).slice(0, SHOW).map(publicView);
      // short cache so a fresh signature shows up for others within seconds
      return json({ entries }, 200, origin, { "Cache-Control": "public, max-age=15" });
    }
    if (pathname === "/entries" && request.method === "POST") return sign(request, env, origin);

    const del = pathname.match(/^\/entries\/([\w-]+)$/);
    if (del && request.method === "DELETE") return remove(request, env, origin, del[1]);

    return json({ error: "Not found." }, 404, origin);
  },
};
