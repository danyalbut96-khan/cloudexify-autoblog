const appId = process.env.DISCORD_APPLICATION_ID;
const guildId = process.env.DISCORD_GUILD_ID;
const token = process.env.DISCORD_BOT_TOKEN;

if (!appId || !guildId || !token) {
  throw new Error("Set DISCORD_APPLICATION_ID, DISCORD_GUILD_ID and DISCORD_BOT_TOKEN.");
}

const commands = [{
  name: "autoblog",
  description: "Check or run Cloudexify AutoBlog",
  options: [
    { type: 1, name: "status", description: "Show the latest automation run" },
    {
      type: 1, name: "run", description: "Generate a dry-run preview",
      options: [{ type: 3, name: "topic", description: "Article topic", required: true, max_length: 240 }],
    },
    {
      type: 1, name: "publish", description: "Run using the configured Blogger draft/live mode",
      options: [{ type: 3, name: "topic", description: "Article topic", required: true, max_length: 240 }],
    },
  ],
}];

const response = await fetch(
  "https://discord.com/api/v10/applications/" + appId + "/guilds/" + guildId + "/commands",
  {
    method: "PUT",
    headers: { authorization: "Bot " + token, "content-type": "application/json" },
    body: JSON.stringify(commands),
  },
);
const body = await response.text();
if (!response.ok) throw new Error("Discord command registration failed (" + response.status + "): " + body);
console.log("Registered /autoblog commands.");
