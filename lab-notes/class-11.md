# Class 11 AI Log - Serving DNS: Conformance

## What I built or worked on today

Continued the Serving DNS challenge on Track A:
- Wrote a test script in hackattic/serving_dns/conformance.py to verify remote queries, trailing dots, type matching, NXDOMAIN responses, repeated queries, and wildcards.
- Verified my nameserver passed all checks.
- Answered the five conceptual questions on DNS.

## Tool used

Pi harness with Gemini 3.8 Flash High.

## How I used AI today: tutor (explain) or typist (write)? - one concrete example

I used AI as both tutor and typist: to understand the questions and to write the conformance script.

## What I wrote / figured out myself

- Resolvers include trailing dots in names (like sweet-dew.cu.), so looking up records fails if trailing dots aren't handled.
- Answers to the five questions:
  - Besides the name, queries carry QTYPE, QCLASS, flags, and ID. QTYPE tells the server which record type to return when a name has multiple records.
  - No registrar is needed because the client queries our server IP and port directly, so there is no need for root domain delegation.
  - Three causes for silence: firewall blocking UDP (tcpdump shows no packets), server listening on 127.0.0.1 instead of 0.0.0.0 (ss -lun shows loopback), or the process crashed (ps aux shows nothing).
  - Wildcard records match subdomains under a parent domain. The server checks parent labels and returns the answer with the queried name.
  - 127.0.0.1 is loopback and only accessible locally. 0.0.0.0 listens on all interfaces, allowing outside traffic to reach the server.
- I was on academic leave during the class discussion, so I worked through these questions individually to catch up.

## How I verified it works

Ran hackattic/serving_dns/conformance.py against my server on port 5301 and confirmed all six checks passed.

## What I still don't understand

I understand the high-level concepts for now, but DNS has so many RFCs and quirks that I likely don't know what I don't know.
