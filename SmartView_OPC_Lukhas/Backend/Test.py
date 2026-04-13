import asyncio
from asyncua import Client
 
ENDPOINT = "opc.tcp://192.168.30.1:4840"
MAX_DEPTH = 3
 
 
def format_name(browse_name) -> str:
    return f"{browse_name.NamespaceIndex}:{browse_name.Name}"
 
 
async def walk(node, depth: int) -> None:
    if depth > MAX_DEPTH:
        return
    children = await node.get_children()
    for child in children:
        browse_name = await child.read_browse_name()
        node_id = child.nodeid.to_string()
        print("  " * depth + f"{node_id}  {format_name(browse_name)}")
        await walk(child, depth + 1)
 
 
async def main() -> None:
    async with Client(url=ENDPOINT) as client:
        print(f"Connected to {ENDPOINT}")
        objects = client.nodes.objects
        await walk(objects, 0)
 
 
if __name__ == "__main__":
    asyncio.run(main())