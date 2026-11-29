# Chapter 3 (Adatgyűjtés) — fact sheet

Raw material for writing the chapter. It is deliberately English bullets, not
prose: write the Hungarian text yourself, from these facts and from memory.
Everything here was checked against the code and the manifests on 2026-11-26.

Do **not** paste the Hungarian paragraph at the end of `docs/SITE_SETS.md`
("Draft for the methods chapter"): Claude wrote it. Write that part yourself
or declare it as a text block.

For each section: what to say, why (that is what the reviewer asks), and
where it lives in the repo.

---

## 3.1 Mérési környezet

- Collection ran on a home server (Debian 13 for S2; Linux Mint for tb-main),
  4 cores, reached over Tailscale. Long jobs as systemd user units so they
  survive logout.
- **Three Tor client instances side by side**, one per arm: `baseline` (no
  bridge), `obfs4`, `snowflake`. Set up by `scripts/collection/setup_tor_instances.sh`.
  - Why our own instances instead of Tor Browser's built-in tor: the three arms
    then differ in the transport only (same Tor version, same config apart from
    the bridge lines), and we have a control port for NEWNYM.
  - Tor version: 0.4.8.10 for tb-main, 0.4.9.12 for S2 (from the manifests).
- **obfs4: our own private bridge** on an Azure VM (resource group `wf-thesis`,
  static IP). Why private: in the spring the volunteer bridge stopped answering
  mid-study, and five replacements from bridges.torproject.org were all
  unreachable the same afternoon (a known BridgeDB problem: it hands out
  offline bridges). A private bridge is the same bridge for every visit.
  Configured with `PublishServerDescriptor 0` and `BridgeDistribution none`, so
  it is never published (`setup_obfs4_bridge.sh`, `docs/LONGITUDINAL_SETUP.md`
  §1b). Don't print the bridge line or IP.
- **Snowflake**: the client is lyrebird; bridge lines taken from Tor Browser's
  bundle. Traffic goes over WebRTC (UDP) to short-lived volunteer proxies.
- Baseline guard **not pinned**. An earlier pin with `StrictNodes 1` stopped
  building circuits when the guard's descriptor changed and lost data (weeks
  38–39 and a site screen). In practice S2's baseline went through one guard
  for 3551 of 3553 visits anyway (tb-main also through the same guard).

## 3.2 Valódi Tor Browser automatizálása

- The önlab collected with headless Chromium through a SOCKS proxy. That is
  not what a Tor user runs: Tor Browser differs in HTTP stack, first-party
  circuit isolation, fingerprinting defences and request pattern. A model
  trained on Chromium traffic says little about Tor Browser. (Source:
  docstring of `scripts/collection/collect_tb.py`.)
- Tool: **tbselenium** (Selenium + geckodriver), headless, Tor Browser pointed
  at our running Tor instance of the arm (`USE_RUNNING_TOR`).
- **Tor Browser 15.0.23** (GPG-verified download), Firefox 140.16.0 ESR engine
  in every capture; geckodriver 0.36; tbselenium in its own venv with
  Selenium 4.28.1 (tbselenium breaks on ≥ 4.29). Headless, no Xvfb needed.

## 3.3 Az oldalhalmazok

Two site sets = two threat models (table in `docs/SITE_SETS.md`):

| | Coverage (S2) | Targeted (tb-main) |
|---|---|---|
| Monitored | screened popular top 50 | sensitive-ish sites |
| Main number | share of visits identified | precision / TPR at low FPR |

- **S2** (the main dataset):
  - Tranco list Y8YJG, top 6000 → 5647 domains after adult filter and
    registrable-domain dedup → screened through the baseline arm: 2226 pass
    (3206 HTTP errors/timeouts, 171 too small, 33 challenge pages, 11 not HTML).
  - Dedup on **where a site lands**, not its domain (e.g. `github.io`
    redirects to a monitored site).
  - Monitored rule: drop infrastructure domains (CDN, DNS, time, certificates,
    ad tech/analytics, APIs, registrars, link redirectors) and duplicates of a
    service already in the set. Reason: the top of Tranco ranks traffic, so it
    is full of domains nobody opens in a browser. The 50 come from ranks 1–228.
    The dropped list with reasons is `sites/s2/dropped.csv` → appendix table.
  - 15 reserves; a 3-visit pilot on every arm. vk.com, snapchat.com and
    pinterest.com failed in Tor Browser and were replaced by the next reserves
    (so the set is "the top 50 that work over Tor"). No swaps after the full
    run started.
  - 500 unmonitored (ranks 310–2082, not filtered for infrastructure, minus
    tb-main's monitored sites) and 100 background sites.
  - **s2-extra**: 1263 further screened sites (ranks 2106–5995), baseline only,
    1182 usable. Only a larger unmonitored *test* pool for precision. Ran
    2026-10-24, through a different guard.
- **tb-main** (the second set): 35 önlab sites + 15 added 2026-09-27 (privacy:
  torproject, eff, signal; news: npr, apnews, dw, spiegel; tech news; Hungarian
  news: 444, 24hu, portfolio; open source). Be honest in the text: about half was
  chosen as "targeted", the rest is there because the önlab used them.
  `--min-visits 30` leaves 43 sites.

## 3.4 Ütemezés (the methodological point; give it space)

- The schedule is cut into *repeats* batches (40 for S2). Batch *k* = the
  *k*-th visit of every monitored site + a 1/40 share of the unmonitored and
  background visits, **shuffled**. Within one slot the **three arms are
  visited back to back, in random order**.
- Why: no arm and no kind of sample is concentrated at any one time, so a
  **chronological split on the repeat index is a split in time for all of
  them alike**. A comparison of transports is then not a comparison of days.
- Fixed schedule seed, so a resumed run rebuilds the same schedule
  (`build_schedule` in `collect_tb.py`).
- Possible figure: a timeline sketch of batches → slots → arms.

## 3.5 Egy látogatás menete

Order of one visit (`capture_one` in `collect_tb.py`):

1. Launch Tor Browser **before** the capture starts (start-up traffic stays out).
2. Start tcpdump, wait 1 s.
3. Load the page. **Timeout 120 s, the same for every arm**, so no transport is
   cut off earlier than another (Snowflake pilot loads took 60–75 s).
4. Wait until the page **settles**: no new resource (Resource Timing API) for
   2 s, at most 15 s. Then 1 s more. Why not a fixed sleep (the önlab used
   18 s): it cuts slow Snowflake loads short and pads fast pages with idle
   keep-alives.
5. Stop the capture, quit the browser (shutdown traffic stays out).
6. Classify the page: ok / load_timeout / load_error / empty / blocked
   (challenge page) / redirected / browser_error. Non-ok pcaps go to
   `_rejected/`.
7. **NEWNYM** on that arm's Tor → fresh circuits for the next visit.
8. Network-caused failures (timeout, load error, empty capture, browser
   error) get one more try (max 2 attempts).

**Capture filter decided after the capture** (`Watch` class):

- obfs4: we know the bridge address, so the filter is set at the start.
- Snowflake: capture all UDP; poll the process's WebRTC ports every 0.5 s,
  cut the capture to those afterwards. The volunteer proxy, and with it the
  port, can change mid-visit.
- Baseline: capture all TCP; record the Tor process's peers, cut afterwards.
  The unpinned Tor may open a connection to a second guard (conflux,
  rotation).
- Both cases were seen in the pilots → a filter fixed at the start would have
  lost part of the trace.

Background-tab visits (baseline only, 20 per monitored site): a second tab
starts loading a random background site, 0.5–3.0 s later the target loads in
the first tab.

Measured from the S2 manifest (ok visits, medians):

| | baseline | obfs4 | Snowflake |
|---|---|---|---|
| capture length | 16.5 s | 11.8 s | 18.3 s |
| page load (monitored) | 8.0 s | 4.7 s | 10.2 s |

(obfs4 fastest: the private bridge is a fast first hop.)

## 3.6 Az összegyűjtött adathalmaz

| | S2 | tb-main |
|---|---|---|
| period | 2026-10-13 – 10-17 | 2026-09-28 – 10-02 |
| visits attempted | 8687 | 8793 |
| ok | 8385 | 7421 |
| monitored ok, baseline / obfs4 / Snowflake | 1988 / 1985 / 1985 | 1755 / 1739 / 1774 |
| unmonitored ok | 478 / 481 / 478 | 424 / 427 / 427 |
| background ok (baseline) | 990 | 875 |
| sites kept by `--min-visits 30` | 50 of 50 (lowest 33) | 43 of 50 |

- S2 failures: 100 load_timeout, 71 empty, 55 load_error, 53 blocked,
  20 redirected, 3 browser_error. Snowflake had the most load timeouts.
- tb-main failures: 682 blocked, 319 load_error, 153 redirected, 111 empty,
  105 load_timeout. Dropped sites: vimeo, medium, gnu, apnews, quora; reuters
  and imdb had no usable visits.
- Comparing the two failure counts is itself a point: screening + pilot (S2)
  vs not (tb-main).
- Captures are not published (only own traffic, but they contain IPs of the
  bridge); only extracted features leave the server.

## 3.7 Üzemeltetési problémák (short, shows engineering)

- **2026-10-14 19:25: /tmp filled.** Selenium copied an ~830 KB profile into
  /tmp at every launch and never removed it; after ~5000 visits the 3.9 GB
  tmpfs was full and every launch failed. Fix: copies go to a directory that is
  emptied before each launch. The 206 failed visits were set aside and
  re-collected; they come about a day after the rest of their batch (a small
  limitation for the interleaving).
- **2026-10-14 21:57 – 10-15 ~23:15: obfs4 bridge down.** The Azure for
  Students subscription expired on its 12-month anniversary and was disabled.
  Renewed; the VM came back on the same static IP. The run was **paused** so
  the obfs4 visits would not use up their attempts and the arms stayed
  interleaved; 3 rows written while it was down were set aside.

## Questions the reviewer will likely ask — make sure the text answers them

- Why the real Tor Browser and not Chromium?
- Why three own Tor instances, and what is different between the arms?
- Is the comparison fair in time? (→ interleaving)
- Why not a fixed capture filter / fixed wait?
- Why this site list, and how were sites dropped? (→ rule + appendix)
- How much data, and how much was lost and why?
