# The room server
Where friends meet over the internet. The host's game opens a room and gets six digits; whoever types them comes in. From there the machines try to reach
each other directly. Where a router does not allow that, the room goes on carrying their messages, so it works either way.

It is one small file (`worker.js`) for Cloudflare's free plan. It keeps nothing and writes nothing down: when the last one leaves, the room is gone.

## Setting it up, once
1. Make a free account at cloudflare.com.
2. Open this address, sign in, and press Deploy:

   https://deploy.workers.cloudflare.com/?url=https://github.com/VictimAutopsy/realmforge/tree/main/server

3. At the end it shows an address like `https://realmforge-rooms.something.workers.dev`. That goes into `js/net/where.json` as `"rooms"`, and the next
   version of the game knows where to meet. Nothing secret is in it.

## What friends can see
Playing directly means that the machines in one game know each other's internet address, as in most games without servers of their own. To find out
one's own address, the game asks one of the public helpers named in `where.json` (`stun`).

## Trying it here
    cd server && npx wrangler dev        # then, in the folder above: node tests/rooms.mjs ws://127.0.0.1:8787
