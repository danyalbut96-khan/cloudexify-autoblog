const encoder = new TextEncoder();

function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "content-type": "application/json; charset=utf-8" },
  });
}

function hexBytes(hex, expectedLength) {
  if (!new RegExp("^[0-9a-f]{" + (expectedLength * 2) + "}$", "i").test(hex || "")) {
    throw new Error("Invalid Ed25519 key or signature.");
  }
  return new Uint8Array(hex.match(/.{2}/g).map((part) => parseInt(part, 16)));
}

async function verifyDiscordRequest(request, body, publicKey) {
  try {
    const timestamp = request.headers.get("X-Signature-Timestamp") || "";
    const signature = request.headers.get("X-Signature-Ed25519") || "";
    const seconds = Number(timestamp);
    if (!Number.isFinite(seconds) || Math.abs(Date.now() / 1000 - seconds) > 300) return false;
    const key = await crypto.subtle.importKey(
      "raw", hexBytes(publicKey, 32), { name: "Ed25519" }, false, ["verify"],
    );
    return await crypto.subtle.verify(
      { name: "Ed25519" }, key, hexBytes(signature, 64), encoder.encode(timestamp + body),
    );
  } catch {
    return false;
  }
}

export function optionsMap(interaction) {
  const result = {};
  for (const item of interaction.data?.options || []) {
    if (item.type === 1) {
      result.subcommand = item.name;
      for (const option of item.options || []) result[option.name] = option.value;
    } else {
      result[item.name] = item.value;
    }
  }
  return result;
}

export function ephemeral(content) {
  return { type: 4, data: { content: String(content).slice(0, 1900), flags: 64 } };
}

export function isModerator(interaction) {
  const permissions = BigInt(interaction.member?.permissions || "0");
  const ADMINISTRATOR = 0x8n;
  const MANAGE_GUILD = 0x20n;
  return (permissions & (ADMINISTRATOR | MANAGE_GUILD)) !== 0n;
}

async function githubRequest(env, path, init = {}) {
  const response = await fetch("https://api.github.com" + path, {
    ...init,
    headers: {
      accept: "application/vnd.github+json",
      authorization: "Bearer " + env.GITHUB_DISPATCH_TOKEN,
      "x-github-api-version": "2022-11-28",
      "user-agent": "Cloudexify-AutoBlog-Discord-Worker",
      ...(init.headers || {}),
    },
  });
  const text = await response.text();
  if (!response.ok) throw new Error("GitHub API returned HTTP " + response.status + ": " + text.slice(0, 250));
  return text ? JSON.parse(text) : {};
}

async function updateOriginal(interaction, env, content) {
  const url = "https://discord.com/api/v10/webhooks/" +
    env.DISCORD_APPLICATION_ID + "/" + interaction.token + "/messages/@original";
  const response = await fetch(url, {
    method: "PATCH",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ content: String(content).slice(0, 1900), allowed_mentions: { parse: [] } }),
  });
  if (!response.ok) throw new Error("Unable to update Discord response (HTTP " + response.status + ").");
}

async function handleCommand(interaction, env, ctx) {
  if (interaction.guild_id !== env.DISCORD_GUILD_ID ||
      interaction.channel_id !== env.DISCORD_CHANNEL_ID) {
    return ephemeral("Use AutoBlog commands only in the configured server and channel.");
  }

  const options = optionsMap(interaction);
  const action = options.subcommand;
  if (action === "status") {
    return { type: 5, data: { flags: 64 } };
  }

  if (!["run", "publish"].includes(action)) return ephemeral("Unknown command.");
  if (!isModerator(interaction)) return ephemeral("Only server administrators or members with Manage Server permission can start jobs.");

  const topic = String(options.topic || "").trim();
  if (!topic || topic.length > 240) return ephemeral("Provide a topic between 1 and 240 characters.");

  return { type: 5, data: { flags: 64 } };
}

async function executeDeferred(interaction, env) {
  const options = optionsMap(interaction);
  if (options.subcommand === "status") {
    const data = await githubRequest(env,
      "/repos/" + env.GITHUB_OWNER + "/" + env.GITHUB_REPO +
      "/actions/workflows/" + env.GITHUB_WORKFLOW + "/runs?branch=main&per_page=1");
    const latest = data.workflow_runs?.[0];
    if (!latest) return updateOriginal(interaction, env, "No AutoBlog workflow runs were found yet.");
    const status = latest.status === "completed" ? latest.conclusion : latest.status;
    return updateOriginal(interaction, env,
      "**AutoBlog status: " + String(status).toUpperCase() + "**\n" +
      (latest.name || "Automation") + " · " + latest.event + "\n" + latest.html_url);
  }

  const action = options.subcommand;
  const inputs = {
    topic: String(options.topic).trim(),
    dry_run: action === "run" ? "true" : "false",
  };
  await githubRequest(env,
    "/repos/" + env.GITHUB_OWNER + "/" + env.GITHUB_REPO +
    "/actions/workflows/" + env.GITHUB_WORKFLOW + "/dispatches",
    { method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ ref: "main", inputs }) });
  const mode = action === "run" ? "dry-run preview" : "configured publishing mode";
  return updateOriginal(interaction, env,
    "AutoBlog " + mode + " has been queued. Follow progress in GitHub Actions.");
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (request.method === "GET" && url.pathname === "/health") {
      return json({ ok: true, service: "cloudexify-autoblog-discord" });
    }
    if (request.method !== "POST" || url.pathname !== "/interactions") {
      return new Response("Not found", { status: 404 });
    }

    const body = await request.text();
    if (!(await verifyDiscordRequest(request, body, env.DISCORD_PUBLIC_KEY))) {
      return new Response("Invalid Discord signature", { status: 401 });
    }

    let interaction;
    try { interaction = JSON.parse(body); }
    catch { return new Response("Invalid JSON", { status: 400 }); }

    if (interaction.type === 1) return json({ type: 1 });
    if (interaction.type !== 2 || interaction.data?.name !== "autoblog") {
      return json(ephemeral("Unsupported interaction."));
    }

    const dedupeKey = "interaction:" + interaction.id;
    if (await env.INTERACTION_DEDUPE.get(dedupeKey)) {
      return json(ephemeral("This interaction was already received."));
    }
    await env.INTERACTION_DEDUPE.put(dedupeKey, "1", { expirationTtl: 86400 });

    const initial = await handleCommand(interaction, env, ctx);
    if (initial.type === 5) {
      ctx.waitUntil((async () => {
        try {
          await executeDeferred(interaction, env);
        } catch (error) {
          await updateOriginal(interaction, env,
            "AutoBlog action failed: " + String(error.message || error).slice(0, 700));
        }
      })());
    }
    return json(initial);
  },
};
