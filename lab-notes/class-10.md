# Class 10 AI Log - Serving DNS

## What I built or worked on today

Set up a DNS server to solve Hackattic's Serving DNS challenge on port 5301 of the class server:
- Verified UDP connectivity to port 5301 using dig from my laptop.
- Implemented hackattic/serving_dns/solve.py using dnslib to handle the records sent by Hackattic.
- Started the server before fetching the problem to beat the 60-second timer.

## Tool used

Pi harness with Gemini 3.8 Flash High.

## How I used AI today: tutor (explain) or typist (write)? - one concrete example

I used AI as both tutor and typist: to understand the concepts and to write the code for the server.

## What I wrote / figured out myself

- Home directories use 700 permissions (drwx------), so students can't see each other's files while ps aux shows running processes.
- Port 53 fails because ports below 1024 require root privileges. Port 8053 binds fine locally but fails from outside because the firewall blocks it.
- The DNS server must start listening before calling the problem endpoint since the 60-second countdown starts on fetch.
- Wildcard records (*.domain) need to return the answer with the actual requested subdomain name.

## How I verified it works

- Queried port 5301 from my laptop with dig and got the test response.
- Ran solve.py against Hackattic playground and live endpoints, both passed with status 200.

## What I still don't understand

I understand the high-level flow for now, but there are probably edge cases in DNS packet structure that I don't know yet.
