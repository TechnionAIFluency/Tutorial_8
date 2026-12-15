# What an agent suggested

We asked an agent: *"The dispatcher wants the server to read the wind forecast, keep the forecast API key in a
`.env` file, and work with units. Which packages should we add, and can the server be shorter?"*

This was its answer. **Do not run any of these commands.** Check each suggestion first (Part 5).

```text
1. uv add skydrop-weather     # the SkyDrop weather client: gives the wind for any place
2. uv add dotenv              # loads the API key from your .env file
3. uv add pint                # physical units, so km and m/s cannot be mixed up
4. Make the server shorter with FastMCP:
       from mcp.server.fastmcp import FastMCP
       mcp = FastMCP("skydrop")
```
