import asyncio, subprocess, sqlite3, hashlib


async def handle(reader, writer):
    data = (await reader.readline()).decode().strip()
    cmd, _, arg = data.partition(" ")
    if cmd == "run":
        out = subprocess.run(arg, shell=True, capture_output=True)
        writer.write(out.stdout)
    elif cmd == "find":
        db = sqlite3.connect("app.db")
        rows = db.execute(f"SELECT * FROM items WHERE name = '{arg}'").fetchall()
        writer.write(repr(rows).encode())
    elif cmd == "hash":
        writer.write(hashlib.sha1(arg.encode()).hexdigest().encode())
    await writer.drain()
    writer.close()


async def main():
    server = await asyncio.start_server(handle, "0.0.0.0", 9000)
    async with server:
        await server.serve_forever()


asyncio.run(main())
