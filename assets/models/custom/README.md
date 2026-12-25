Replacement models. A file here wins over the generated one with the same name:

- characters: `hero.glb`, `goblin.glb`, `knight.glb`, ... (names in `scripts/visuals/visual_catalog.gd`)
- weapons: `sword.glb`, `longbow.glb`, `arrow.glb`, ...
- world: `chest.glb`, `crate.glb`, `mountain.glb`, `peak.glb`, `pickup.glb`, `challenge.glb`, `dummy.glb`

Characters look along -Z with the feet at the origin and are about 1.8 m tall. Clips are matched by name:
`idle`, `walk`, `run`, `attack`, `hit`, `death`; optional `cast`, `shoot_bow`, `shoot_crossbow`, `swim`,
`climb`, `jump`, `fall`. Bones named `Prop.R`, `Prop.L` and `Shield.L` hold the weapons.
