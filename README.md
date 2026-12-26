# Claude skills for running a business with AI agents

**32 agent skills from a small agency that runs 20+ Claude Code sessions in parallel, every day, for real clients.**

Each skill fixes a problem that kept happening in that setup: the agent said "done" without checking, sent a wrong price to a client, paused more than it was asked to, got stuck mid-task overnight, burned the plan on the expensive model, or redid the same work three times. Each one comes from real repeated failures in that setup. Most skills' own repos show what changes with the skill and without it; the newest ones say plainly when no test has been run yet.

Mostly plain instructions (`SKILL.md`). Five include short Python scripts you can read first: `hora-exacta` (reads the computer clock and asks one public IP-location service, ipwho.is, for the city and time zone, cached for 6 hours), `skill-harvest`, `session-watchdog`, `browser-file-upload` and `heavy-job-turns` (local files only, no network; the last one runs the command you give it). They work in Claude Code and in any agent that reads `SKILL.md` skills.

## Install

All of them, with the [skills CLI](https://skills.sh) (it asks which ones you want):

```bash
npx skills@1.8.1 add https://github.com/RabbitDesigns22/claude-skills/tree/0473ccfff02d0aaf095b559ef60b9312fa273445
```

As a Claude Code plugin:

```
/plugin marketplace add RabbitDesigns22/claude-skills
/plugin install rabbit-skills@rabbit-skills
```

Or copy any folder from `skills/` into `~/.claude/skills/`.

## Get it right the first time

| Skill | What it fixes |
|---|---|
| [full-power](skills/full-power) | the best the model can do on high-stakes work: strongest model only for the hard step, best-of-N with a judge, fresh-eyes verifier |
| [one-pass](skills/one-pass) | stops paying tokens for rework: acceptance list first, read once, no blind retries |
| [never-twice](skills/never-twice) | a shared error log so no session repeats a known mistake |
| [one-answer](skills/one-answer) | one thought-through answer instead of plan, fix, new plan |
| [study-first](skills/study-first) | reads everything in full and answers point by point, no invented details |
| [source-every-fact](skills/source-every-fact) | every price, phone and name on a post traced to its source, nothing added |
| [published-vs-planned](skills/published-vs-planned) | says "published" only for what it saw live, Facebook and Instagram checked apart |
| [only-what-was-asked](skills/only-what-was-asked) | "pause only Google Ads" pauses only Google Ads, and proves the rest did not move |
| [change-without-breaking](skills/change-without-breaking) | fixes the one thing asked and proves everything that worked still works: checkpoint, look-alike tests, before/after diff |
| [build-on-what-worked](skills/build-on-what-worked) | starts from the piece that already worked, matches every point it had, beats it on one, shows the side-by-side |

## Run many sessions without chaos

| Skill | What it fixes |
|---|---|
| [model-per-chat](skills/model-per-chat) | the right model for each chat: cheap base, climbs to the top model only for the hard or irreversible step |
| [session-watchdog](skills/session-watchdog) | finds the sessions that got stuck mid-task and wakes them on your yes |
| [heavy-job-turns](skills/heavy-job-turns) | many sessions on one computer take turns on renders, builds and full test suites, with a real line that survives crashes |
| [in-the-loop](skills/in-the-loop) | a live board so parallel sessions know what the others changed |
| [skill-harvest](skills/skill-harvest) | reads all your sessions and finds the skills you are missing or forgot to load |
| [hora-exacta](skills/hora-exacta) | real date and time in every message, so nothing lands on the wrong day |
| [pimp-my-claude](skills/pimp-my-claude) | every session loads only the plugins and connectors some work uses, removed one at a time on your yes, without the pre-checked connector trap |

## Work with the owner, not around them

| Skill | What it fixes |
|---|---|
| [hands-on](skills/hands-on) | the agent does what it can and only asks you for codes, keys and payments |
| [do-it-now](skills/do-it-now) | an order starts in the same turn, no "noted for Monday" |
| [no-obvious-questions](skills/no-obvious-questions) | the agent stops asking what it already knows or can look up; real questions go out once, with its recommendation |
| [captcha-handoff](skills/captcha-handoff) | you click "I'm not a robot" and the agent carries on by itself, no "done" message; it never takes over your tab |
| [browser-file-upload](skills/browser-file-upload) | the agent uploads local files into a page itself (input or drop zone), checked by SHA-256, instead of asking you to |
| [report-now](skills/report-now) | a status report checked live right now, never an old one |
| [sort-me-out](skills/sort-me-out) | one ordered list of what is urgent, waiting and forgotten |
| [easy-for-them](skills/easy-for-them) | steps people actually follow: direct link, one action per line |

## Sell and advertise

| Skill | What it fixes |
|---|---|
| [whatsapp-closer](skills/whatsapp-closer) | evidence-ranked rules for a WhatsApp sales assistant that closes |
| [whatsapp-number-onboarding](skills/whatsapp-number-onboarding) | connect a number to the WhatsApp Cloud API in the safe order |
| [small-budget-ads](skills/small-budget-ads) | Meta Ads rules for 1-5 USD a day ad sets |
| [google-ads-one-change](skills/google-ads-one-change) | a small Search campaign turned expensive: check tracking first, then one change on your yes, measured before the next |
| [proposal-pdf](skills/proposal-pdf) | short PDF proposals with every price checked against its source |
| [music-by-niche](skills/music-by-niche) | music that matches the client's business, never repeated for a client or across clients in 3 weeks |
| [reel-effects-hyperframes](skills/reel-effects-hyperframes) | ~80 trending reel effects mapped to real HyperFrames blocks (or an honest "by hand"), Meta ad rules, 8-block script |

Each skill also has its own repo with a longer README and, for most of them, a with/without example: `github.com/RabbitDesigns22/<skill-name>`.

## Español

32 skills para agentes de IA, sacadas de una agencia chica que trabaja todos los días con más de 20 sesiones de Claude Code en paralelo y clientes reales. Cada una arregla un problema que se repetía: decir "listo" sin comprobar, mandar un precio mal, apagar más de lo pedido, quedarse pegado de noche, gastar el plan en el modelo caro. La mayoría de los repos muestra qué cambia con la skill y sin ella.

Instalar todas: `npx skills@1.8.1 add https://github.com/RabbitDesigns22/claude-skills/tree/0473ccfff02d0aaf095b559ef60b9312fa273445`

If one of them saved you a redo, a star here helps other people find them.

## License

MIT. Made by [Rabbit Designs](https://github.com/RabbitDesigns22).
