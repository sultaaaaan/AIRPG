# Turn-based combat — decisions

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Scope | Reusable server-authoritative system; rewrite AI around turns | Multiplayer and abilities must plug into the same rule set | combat needs a second game mode |
| Combat start | Attack / aggro starts combat for nearby creatures | Keeps the arena free-roam until someone commits | stealth, surprise or manual encounters |
| Participants | Creatures within 12 units (60 ft) of the initiator | Close to D&D encounter distance | maps get much larger |
| Late joiners | Join when they enter the 12-unit radius of any participant | Keeps the fight alive and matches the arena | queue churn becomes a problem |
| Sides | Players are a party; monsters are enemies; a player attacked by another player becomes their enemy | Matches D&D and still allows PvP duels | full team/faction editor is added |
| Monster respawn | The skeleton does not respawn after death | Defeat is meaningful | new encounters or waves are added |
| Movement | Free WASD, no grid, movement budget = speed_ft × 0.2 units per turn | Reuses the existing controller and camera | tactical grid is wanted |
| Action economy | 1 action + 1 bonus action + movement | Matches D&D and gives abilities meaningful costs | simpler mode is requested |
| Targeting | Select action first, then LMB a target; self/AoE actions fire immediately | No accidental clicks; explicit intent | a more action-bar-driven UI is preferred |
| Turn timer | 60 s, server auto-ends the turn | Prevents stalled matches | a no-timer mode is added |
| Timed effects | One round = 6 s; cooldowns/buffs/statuses tick at round start in combat | Turn-based durations should not depend on real time | spells need per-turn durations |
| Death | Dead creatures skip turns; players revive after combat; monsters leave the queue | Keeps the queue stable | in-combat revival is requested |
| Initiative | d20 + initiative bonus; ties by bonus, then server order | Standard D&D ordering | a different tie-break is wanted |
| AI pacing | Server plays an AI turn after ~0.7 s | Players can read the queue | AI should act instantly |
| Combat end | One faction has no participants left: dead or escaped | A fight can be won, lost or left | objectives are added |
| Leaving combat | End your turn over 20 units from every enemy after moving away from them | A clear rule for players and monsters; archers standing far back stay in | maps get much larger |
| Dash | Action (bonus action with Cunning Action) gives one more movement budget | Without it nobody outruns an equally fast enemy | — |
| Monster morale | Low health, not winning, failed Wisdom save DC 10; fearless kinds never run | Enemies run when it makes sense for them | per-monster personalities are wanted |
| Movement authority | Owner simulates movement within the turn; server gates turns/actions/ranges | Reuses the existing controller; prototype-level anti-cheat | competitive integrity becomes critical |

## Open / deferred

- Opportunity attacks and reactions — not modelled.
- Surprise, hiding and cover — not modelled.
- Late combat joining — **assumed** disabled.
- Movement anti-cheat — **assumed** prototype-level; server validates action ranges but not every step.
