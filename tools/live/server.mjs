// Serves the simulator preview (serve-sim) on one port, behind a secret key, for a tunnel to expose.
// Open /?k=<key> once: it sets a cookie and redirects to the preview. Requests without the cookie get 403.
import http from "node:http";
import { simMiddleware } from "serve-sim/middleware";

const KEY = process.env.LIVE_KEY;
const PORT = Number(process.env.PORT || 3000);
if (!KEY || KEY.length < 16) {
  console.error("LIVE_KEY is missing or too short");
  process.exit(1);
}

// serve-sim refuses remote clients without its own token; the helper was started with the same one.
const sim = simMiddleware({ basePath: "/.sim", proxyHelpers: true, authToken: KEY });

function hasKey(req) {
  const cookies = Object.fromEntries(
    (req.headers.cookie || "").split(";").map((c) => c.trim().split("=")).filter((p) => p.length === 2),
  );
  return cookies.simk === KEY;
}

// Tunnels end TLS for us; tell serve-sim so its stream and control sockets use https/wss.
function markHttps(req) {
  const host = (req.headers.host || "").split(":")[0];
  if (host !== "localhost" && host !== "127.0.0.1") req.headers["x-forwarded-proto"] = "https";
  // Our own key check has passed by the time this matters; hand serve-sim its token.
  req.headers.authorization = `Bearer ${KEY}`;
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url, "http://localhost");
  if (url.searchParams.get("k") === KEY) {
    res.writeHead(302, {
      "Set-Cookie": `simk=${KEY}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=43200`,
      Location: "/.sim",
    });
    return res.end();
  }
  if (!hasKey(req)) {
    res.writeHead(403, { "Content-Type": "text/plain; charset=utf-8" });
    return res.end("Forbidden");
  }
  markHttps(req);
  if (url.pathname === "/") {
    res.writeHead(302, { Location: "/.sim" });
    return res.end();
  }
  sim(req, res, () => {
    res.statusCode = 404;
    res.end("Not found");
  });
});

server.on("upgrade", (req, socket, head) => {
  if (!hasKey(req)) {
    socket.destroy();
    return;
  }
  markHttps(req);
  sim.handleUpgrade(req, socket, head);
});

server.listen(PORT, () => console.log(`preview on http://localhost:${PORT}`));
